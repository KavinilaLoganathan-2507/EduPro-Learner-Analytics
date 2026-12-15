"""Relational integration across Users, Transactions, Courses, and Teachers."""

from typing import Dict
import pandas as pd


def build_enrollments_master(cleaned_datasets: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Create transaction-level analytical dataset via left joins preserving all transactions.

    Join strategy:
        Transactions LEFT JOIN Users (on UserID)
                     LEFT JOIN Courses (on CourseID)
                     LEFT JOIN Teachers (on TeacherID, prefixed to avoid Age/Gender collision)
    """
    tx = cleaned_datasets["Transactions"].copy()
    users = cleaned_datasets["Users"][
        ["UserID", "UserName", "Age", "AgeGroup", "AgeGroupLabel", "Gender"]
    ].copy()
    courses = cleaned_datasets["Courses"][
        [
            "CourseID",
            "CourseName",
            "CourseDisplayName",
            "CourseCategory",
            "CourseType",
            "CourseLevel",
            "CoursePrice",
            "CourseDuration",
            "CourseRating",
        ]
    ].copy()
    teachers = cleaned_datasets["Teachers"].rename(
        columns={
            "Age": "TeacherAge",
            "Gender": "TeacherGender",
            "Expertise": "TeacherExpertise",
            "YearsOfExperience": "TeacherYearsOfExperience",
        }
    )[
        [
            "TeacherID",
            "TeacherName",
            "TeacherAge",
            "TeacherGender",
            "TeacherExpertise",
            "TeacherYearsOfExperience",
            "TeacherRating",
        ]
    ]

    initial_rows = len(tx)
    master = (
        tx.merge(users, on="UserID", how="left", validate="many_to_one")
        .merge(courses, on="CourseID", how="left", validate="many_to_one")
        .merge(teachers, on="TeacherID", how="left", validate="many_to_one")
    )

    if len(master) != initial_rows:
        raise AssertionError(
            f"Row count changed after relational joins: {initial_rows} -> {len(master)}"
        )

    master["IsOrphanRecord"] = (
        master["UserName"].isna() | master["CourseName"].isna() | master["TeacherName"].isna()
    )
    master["IsTeacherExpertiseMatch"] = master["CourseCategory"] == master["TeacherExpertise"]
    return master


def build_learner_profiles(
    users_df: pd.DataFrame, enrollments_master: pd.DataFrame
) -> pd.DataFrame:
    """Aggregate enrollment behavior to the unique learner level (1 row per UserID)."""
    valid_tx = enrollments_master[~enrollments_master["IsOrphanRecord"]].copy()

    def _safe_mode(series: pd.Series) -> str:
        modes = series.mode()
        return str(modes.iloc[0]) if not modes.empty else "N/A"

    agg = (
        valid_tx.groupby("UserID", as_index=False)
        .agg(
            TotalEnrollments=("TransactionID", "count"),
            DistinctCourses=("CourseID", "nunique"),
            DistinctCategories=("CourseCategory", "nunique"),
            DistinctLevels=("CourseLevel", "nunique"),
            FreeEnrollments=("CourseType", lambda s: int((s == "Free").sum())),
            PaidEnrollments=("CourseType", lambda s: int((s == "Paid").sum())),
            BeginnerEnrollments=("CourseLevel", lambda s: int((s == "Beginner").sum())),
            IntermediateEnrollments=("CourseLevel", lambda s: int((s == "Intermediate").sum())),
            AdvancedEnrollments=("CourseLevel", lambda s: int((s == "Advanced").sum())),
            AvgCourseDuration=("CourseDuration", "mean"),
            AvgCourseRating=("CourseRating", "mean"),
            PrimaryCategory=("CourseCategory", _safe_mode),
            PrimaryLevel=("CourseLevel", _safe_mode),
            FirstEnrollmentDate=("TransactionDate", "min"),
            LastEnrollmentDate=("TransactionDate", "max"),
        )
    )

    profiles = users_df.merge(agg, on="UserID", how="left")
    count_cols = [
        "TotalEnrollments",
        "DistinctCourses",
        "DistinctCategories",
        "DistinctLevels",
        "FreeEnrollments",
        "PaidEnrollments",
        "BeginnerEnrollments",
        "IntermediateEnrollments",
        "AdvancedEnrollments",
    ]
    for col in count_cols:
        profiles[col] = profiles[col].fillna(0).astype(int)

    denom = profiles["TotalEnrollments"].replace(0, pd.NA)
    profiles["FreeShare"] = (profiles["FreeEnrollments"] / denom).fillna(0.0)
    profiles["PaidShare"] = (profiles["PaidEnrollments"] / denom).fillna(0.0)
    profiles["BeginnerShare"] = (profiles["BeginnerEnrollments"] / denom).fillna(0.0)
    profiles["IntermediateShare"] = (profiles["IntermediateEnrollments"] / denom).fillna(0.0)
    profiles["AdvancedShare"] = (profiles["AdvancedEnrollments"] / denom).fillna(0.0)
    profiles["ActiveSpanDays"] = (
        (profiles["LastEnrollmentDate"] - profiles["FirstEnrollmentDate"]).dt.days.fillna(0).astype(int)
    )
    profiles["ActivityTier"] = profiles["TotalEnrollments"].apply(
        lambda x: "Power Learner (9+ courses)"
        if x >= 9
        else ("Moderate Learner (2-8 courses)" if x >= 2 else "Single-Course Learner (1 course)")
    )
    return profiles
