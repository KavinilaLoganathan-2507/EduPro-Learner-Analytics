"""Exploratory Data Analysis, cross-tabulation, concentration, and statistical association engine."""

from typing import Any, Dict, Tuple
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

from src.config import AGE_SHORT_LABELS, COURSE_LEVEL_ORDER


def compute_demographic_summary(filtered_master: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """Compute unique-learner demographic tables (AgeGroup, Gender, AgeGroup x Gender)."""
    if filtered_master.empty:
        return {"age_group": pd.DataFrame(), "gender": pd.DataFrame(), "age_x_gender": pd.DataFrame()}

    learners = filtered_master.drop_duplicates(subset=["UserID"]).copy()

    age_group = (
        learners.groupby("AgeGroup", observed=False)["UserID"]
        .count()
        .reindex(AGE_SHORT_LABELS, fill_value=0)
        .reset_index(name="Learners")
    )
    age_group["SharePct"] = (age_group["Learners"] / age_group["Learners"].sum() * 100).round(2)

    gender = (
        learners["Gender"]
        .value_counts()
        .rename_axis("Gender")
        .reset_index(name="Learners")
    )
    gender["SharePct"] = (gender["Learners"] / gender["Learners"].sum() * 100).round(2)

    age_x_gender = pd.crosstab(learners["AgeGroup"], learners["Gender"]).reindex(
        index=AGE_SHORT_LABELS, fill_value=0
    )

    return {"age_group": age_group, "gender": gender, "age_x_gender": age_x_gender}


def compute_enrollment_trends(filtered_master: pd.DataFrame) -> pd.DataFrame:
    """Compute monthly enrollment volume, active learners, and MoM change."""
    if filtered_master.empty:
        return pd.DataFrame()

    monthly = (
        filtered_master.groupby("TransactionMonth", as_index=False)
        .agg(
            Enrollments=("TransactionID", "count"),
            ActiveLearners=("UserID", "nunique"),
            FreeEnrollments=("CourseType", lambda s: int((s == "Free").sum())),
            PaidEnrollments=("CourseType", lambda s: int((s == "Paid").sum())),
        )
        .sort_values("TransactionMonth")
        .reset_index(drop=True)
    )
    monthly["MoMGrowthPct"] = monthly["Enrollments"].pct_change().mul(100).round(2)
    return monthly


def compute_course_rankings(
    filtered_master: pd.DataFrame, courses_df: pd.DataFrame
) -> pd.DataFrame:
    """Compute enrollment volume and share per CourseID (never conflating duplicate CourseNames)."""
    if filtered_master.empty:
        return pd.DataFrame()

    counts = (
        filtered_master.groupby("CourseID", as_index=False)
        .agg(
            Enrollments=("TransactionID", "count"),
            UniqueLearners=("UserID", "nunique"),
        )
    )
    merged = courses_df.merge(counts, on="CourseID", how="left")
    merged["Enrollments"] = merged["Enrollments"].fillna(0).astype(int)
    merged["UniqueLearners"] = merged["UniqueLearners"].fillna(0).astype(int)
    total = merged["Enrollments"].sum()
    merged["SharePct"] = (merged["Enrollments"] / total * 100).round(2) if total else 0.0
    return merged.sort_values(["Enrollments", "CourseID"], ascending=[False, True]).reset_index(
        drop=True
    )


def compute_supply_vs_demand(
    filtered_master: pd.DataFrame, courses_df: pd.DataFrame, dimension: str = "CourseCategory"
) -> pd.DataFrame:
    """Compare catalog course supply share vs. actual enrollment demand share."""
    supply = (
        courses_df.groupby(dimension, as_index=False)["CourseID"]
        .nunique()
        .rename(columns={"CourseID": "CourseCount"})
    )
    supply["SupplySharePct"] = (supply["CourseCount"] / supply["CourseCount"].sum() * 100).round(2)

    if filtered_master.empty:
        supply["Enrollments"] = 0
        supply["DemandSharePct"] = 0.0
        supply["DemandSupplyGapPct"] = -supply["SupplySharePct"]
        return supply

    demand = (
        filtered_master.groupby(dimension, as_index=False)["TransactionID"]
        .count()
        .rename(columns={"TransactionID": "Enrollments"})
    )
    merged = supply.merge(demand, on=dimension, how="left")
    merged["Enrollments"] = merged["Enrollments"].fillna(0).astype(int)
    total_tx = merged["Enrollments"].sum()
    merged["DemandSharePct"] = (
        (merged["Enrollments"] / total_tx * 100).round(2) if total_tx else 0.0
    )
    merged["DemandSupplyGapPct"] = (merged["DemandSharePct"] - merged["SupplySharePct"]).round(2)
    merged["EnrollmentsPerCourse"] = (
        merged["Enrollments"] / merged["CourseCount"].replace(0, np.nan)
    ).round(1)
    return merged.sort_values("Enrollments", ascending=False).reset_index(drop=True)


def compute_crosstab_with_stats(
    df: pd.DataFrame, row_col: str, col_col: str
) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """Compute counts crosstab, row-normalized (%) crosstab, and Chi-square / Cramer's V."""
    if df.empty or df[row_col].nunique() < 2 or df[col_col].nunique() < 2:
        ct = pd.crosstab(df[row_col], df[col_col]) if not df.empty else pd.DataFrame()
        return ct, pd.DataFrame(), {"valid": False, "reason": "Insufficient distinct groups for test"}

    ct = pd.crosstab(df[row_col], df[col_col])
    if row_col == "AgeGroup":
        ct = ct.reindex(index=[g for g in AGE_SHORT_LABELS if g in ct.index])
    if col_col == "CourseLevel":
        ct = ct.reindex(columns=[lvl for lvl in COURSE_LEVEL_ORDER if lvl in ct.columns])

    ct_pct = ct.div(ct.sum(axis=1), axis=0).mul(100).round(2)

    chi2, p_val, dof, expected = chi2_contingency(ct)
    n = ct.to_numpy().sum()
    min_dim = min(ct.shape) - 1
    cramers_v = float(np.sqrt(chi2 / (n * min_dim))) if (n > 0 and min_dim > 0) else 0.0
    low_expected_cells = int((expected < 5).sum())

    stats = {
        "valid": True,
        "chi2": round(float(chi2), 4),
        "p_value": float(p_val),
        "dof": int(dof),
        "cramers_v": round(cramers_v, 4),
        "low_expected_cells": low_expected_cells,
        "significant_at_05": bool(p_val < 0.05),
    }
    return ct, ct_pct, stats


def compute_pareto_concentration(filtered_master: pd.DataFrame) -> Dict[str, Any]:
    """Compute Lorenz/Pareto enrollment concentration across active learners."""
    if filtered_master.empty:
        return {"distribution": pd.DataFrame(), "top_10_pct_share": 0.0, "top_20_pct_share": 0.0, "gini": 0.0}

    user_counts = (
        filtered_master.groupby("UserID", as_index=False)["TransactionID"]
        .count()
        .rename(columns={"TransactionID": "CoursesEnrolled"})
        .sort_values("CoursesEnrolled", ascending=False)
        .reset_index(drop=True)
    )
    n_users = len(user_counts)
    total_tx = user_counts["CoursesEnrolled"].sum()
    user_counts["CumUsersPct"] = ((user_counts.index + 1) / n_users * 100).round(2)
    user_counts["CumEnrollmentsPct"] = (
        user_counts["CoursesEnrolled"].cumsum() / total_tx * 100
    ).round(2)

    top_10_idx = max(1, int(np.ceil(n_users * 0.10))) - 1
    top_20_idx = max(1, int(np.ceil(n_users * 0.20))) - 1

    # Gini coefficient of enrollments per user
    vals = np.sort(user_counts["CoursesEnrolled"].to_numpy(dtype=float))
    index = np.arange(1, n_users + 1)
    gini = float((np.sum((2 * index - n_users - 1) * vals)) / (n_users * np.sum(vals))) if total_tx else 0.0

    dist = (
        user_counts["CoursesEnrolled"]
        .value_counts()
        .sort_index()
        .rename_axis("CoursesEnrolled")
        .reset_index(name="Learners")
    )
    dist["LearnerSharePct"] = (dist["Learners"] / n_users * 100).round(2)
    dist["TotalEnrollments"] = dist["CoursesEnrolled"] * dist["Learners"]
    dist["EnrollmentSharePct"] = (dist["TotalEnrollments"] / total_tx * 100).round(2)

    return {
        "distribution": dist,
        "lorenz_df": user_counts,
        "top_10_pct_share": float(user_counts.loc[top_10_idx, "CumEnrollmentsPct"]),
        "top_20_pct_share": float(user_counts.loc[top_20_idx, "CumEnrollmentsPct"]),
        "gini": round(gini, 4),
    }


def compute_category_cooccurrence(filtered_master: pd.DataFrame) -> pd.DataFrame:
    """Compute Category-to-Category co-enrollment affinity matrix across multi-course learners."""
    if filtered_master.empty:
        return pd.DataFrame()

    user_cats = filtered_master[["UserID", "CourseCategory"]].drop_duplicates()
    binary_matrix = pd.crosstab(user_cats["UserID"], user_cats["CourseCategory"])
    cooccurrence = binary_matrix.T.dot(binary_matrix)
    return cooccurrence
