"""Non-destructive data quality and referential integrity auditing."""

from typing import Any, Dict, List
import pandas as pd

PLACEHOLDER_STRINGS = {"", "na", "n/a", "null", "none", "unknown", "-", "?"}


def _count_placeholders(series: pd.Series) -> int:
    if series.dtype == object or pd.api.types.is_string_dtype(series):
        cleaned = series.dropna().astype(str).str.strip().str.lower()
        return int(cleaned.isin(PLACEHOLDER_STRINGS).sum())
    return 0


def _count_whitespace_issues(series: pd.Series) -> int:
    if series.dtype == object or pd.api.types.is_string_dtype(series):
        non_null = series.dropna().astype(str)
        return int((non_null != non_null.str.strip()).sum())
    return 0


def audit_sheet(df: pd.DataFrame, sheet_name: str, primary_key: str) -> Dict[str, Any]:
    """Run column-level and table-level quality checks on a single sheet."""
    column_checks: List[Dict[str, Any]] = []
    for col in df.columns:
        ser = df[col]
        column_checks.append(
            {
                "Sheet": sheet_name,
                "Column": col,
                "Dtype": str(ser.dtype),
                "NonNull": int(ser.notna().sum()),
                "Missing": int(ser.isna().sum()),
                "Placeholders": _count_placeholders(ser),
                "WhitespaceIssues": _count_whitespace_issues(ser),
                "UniqueValues": int(ser.nunique(dropna=True)),
            }
        )

    pk_dups = int(df[primary_key].duplicated().sum()) if primary_key in df.columns else None
    exact_dups = int(df.duplicated().sum())

    return {
        "sheet": sheet_name,
        "rows": int(len(df)),
        "columns": int(df.shape[1]),
        "primary_key": primary_key,
        "pk_duplicates": pk_dups,
        "exact_row_duplicates": exact_dups,
        "column_report": pd.DataFrame(column_checks),
    }


def run_full_quality_audit(datasets: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    """Audit all EduPro sheets, cross-sheet foreign keys, dates, prices, and anomalies."""
    pk_map = {
        "Users": "UserID",
        "Teachers": "TeacherID",
        "Courses": "CourseID",
        "Transactions": "TransactionID",
    }

    sheet_summaries: List[Dict[str, Any]] = []
    column_frames: List[pd.DataFrame] = []

    for name, pk in pk_map.items():
        if name not in datasets:
            continue
        res = audit_sheet(datasets[name], name, pk)
        sheet_summaries.append(
            {
                "Sheet": res["sheet"],
                "Rows": res["rows"],
                "Columns": res["columns"],
                "PrimaryKey": res["primary_key"],
                "PKDuplicates": res["pk_duplicates"],
                "ExactRowDuplicates": res["exact_row_duplicates"],
                "TotalMissing": int(res["column_report"]["Missing"].sum()),
                "TotalPlaceholders": int(res["column_report"]["Placeholders"].sum()),
            }
        )
        column_frames.append(res["column_report"])

    users = datasets["Users"]
    courses = datasets["Courses"]
    teachers = datasets["Teachers"]
    tx = datasets["Transactions"]

    # Age IQR outliers
    ages = pd.to_numeric(users["Age"], errors="coerce")
    q1, q3 = ages.quantile(0.25), ages.quantile(0.75)
    iqr = q3 - q1
    age_outliers = int(((ages < q1 - 1.5 * iqr) | (ages > q3 + 1.5 * iqr)).sum())

    # Duplicate CourseName detection
    dup_course_names = courses[courses["CourseName"].duplicated(keep=False)].sort_values("CourseName")

    # TransactionDate parsing check
    parsed_dates = pd.to_datetime(tx["TransactionDate"], errors="coerce")
    invalid_dates = int(parsed_dates.isna().sum())

    # Duplicate (UserID, CourseID) enrollments
    repeat_uc_pairs = int(tx.duplicated(subset=["UserID", "CourseID"]).sum())

    # Referential integrity
    u_ids = set(users["UserID"])
    c_ids = set(courses["CourseID"])
    t_ids = set(teachers["TeacherID"])

    tx_u_ids = set(tx["UserID"])
    tx_c_ids = set(tx["CourseID"])
    tx_t_ids = set(tx["TeacherID"])

    orphan_user_tx = int((~tx["UserID"].isin(u_ids)).sum())
    orphan_course_tx = int((~tx["CourseID"].isin(c_ids)).sum())
    orphan_teacher_tx = int((~tx["TeacherID"].isin(t_ids)).sum())

    inactive_users = int(len(u_ids - tx_u_ids))
    zero_enrollment_courses = int(len(c_ids - tx_c_ids))
    inactive_teachers = int(len(t_ids - tx_t_ids))

    # Amount vs CoursePrice consistency
    tx_price_merged = tx[["TransactionID", "CourseID", "Amount"]].merge(
        courses[["CourseID", "CourseType", "CoursePrice"]], on="CourseID", how="left"
    )
    price_mismatches = int(
        (tx_price_merged["Amount"].round(2) != tx_price_merged["CoursePrice"].round(2)).sum()
    )

    # Teacher Expertise vs CourseCategory alignment
    tx_exp_merged = tx[["TransactionID", "CourseID", "TeacherID"]].merge(
        courses[["CourseID", "CourseCategory"]], on="CourseID", how="left"
    ).merge(teachers[["TeacherID", "Expertise"]], on="TeacherID", how="left")
    expertise_matches = int((tx_exp_merged["CourseCategory"] == tx_exp_merged["Expertise"]).sum())

    integrity_summary = {
        "AgeMin": float(ages.min()),
        "AgeMax": float(ages.max()),
        "AgeOutliersIQR": age_outliers,
        "InvalidDates": invalid_dates,
        "DateMin": str(parsed_dates.min().date()) if invalid_dates < len(tx) else None,
        "DateMax": str(parsed_dates.max().date()) if invalid_dates < len(tx) else None,
        "DuplicateCourseNameRows": int(len(dup_course_names)),
        "DuplicateCourseNames": sorted(dup_course_names["CourseName"].unique().tolist()),
        "RepeatUserCourseEnrollments": repeat_uc_pairs,
        "OrphanUserTransactions": orphan_user_tx,
        "OrphanCourseTransactions": orphan_course_tx,
        "OrphanTeacherTransactions": orphan_teacher_tx,
        "InactiveUsersCount": inactive_users,
        "ZeroEnrollmentCoursesCount": zero_enrollment_courses,
        "InactiveTeachersCount": inactive_teachers,
        "PriceAmountMismatches": price_mismatches,
        "TeacherExpertiseMatchCount": expertise_matches,
        "TeacherExpertiseMatchPct": round(expertise_matches / len(tx) * 100, 2) if len(tx) else 0.0,
    }

    return {
        "sheet_summary": pd.DataFrame(sheet_summaries),
        "column_details": pd.concat(column_frames, ignore_index=True) if column_frames else pd.DataFrame(),
        "duplicate_course_names_df": dup_course_names,
        "integrity_summary": integrity_summary,
    }
