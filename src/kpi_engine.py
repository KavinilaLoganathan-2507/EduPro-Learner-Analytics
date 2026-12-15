"""Verified KPI calculation engine grounded strictly in EduPro schema."""

from typing import Any, Dict, Optional
import pandas as pd


def compute_kpis(
    filtered_master: pd.DataFrame,
    users_df: Optional[pd.DataFrame] = None,
    courses_df: Optional[pd.DataFrame] = None,
) -> Dict[str, Any]:
    """Compute core descriptive KPIs for a filtered enrollment slice.

    All metrics strictly measure enrollment transactions and learner demographics,
    never conflating enrollments with course completion.
    """
    total_registered_users = int(users_df["UserID"].nunique()) if users_df is not None else 0
    total_catalog_courses = int(courses_df["CourseID"].nunique()) if courses_df is not None else 0

    if filtered_master.empty:
        return {
            "total_enrollments": 0,
            "unique_user_course_pairs": 0,
            "active_learners": 0,
            "total_registered_users": total_registered_users,
            "learner_activation_pct": 0.0,
            "avg_courses_per_learner": 0.0,
            "multi_course_learner_pct": 0.0,
            "power_learner_pct": 0.0,
            "power_learner_enrollment_share_pct": 0.0,
            "active_courses": 0,
            "total_catalog_courses": total_catalog_courses,
            "catalog_utilization_pct": 0.0,
            "free_enrollment_pct": 0.0,
            "paid_enrollment_pct": 0.0,
            "avg_learner_age": 0.0,
            "median_learner_age": 0.0,
            "female_learner_pct": 0.0,
            "male_learner_pct": 0.0,
            "avg_category_diversity": 0.0,
            "top_category": "N/A",
            "top_category_share_pct": 0.0,
            "orphan_rate_pct": 0.0,
        }

    total_enrollments = int(len(filtered_master))
    unique_pairs = int(filtered_master.drop_duplicates(subset=["UserID", "CourseID"]).shape[0])
    active_learners = int(filtered_master["UserID"].nunique())
    active_courses = int(filtered_master["CourseID"].nunique())

    user_enroll_counts = filtered_master.groupby("UserID")["TransactionID"].count()
    multi_course_users = int((user_enroll_counts >= 2).sum())
    power_users_mask = user_enroll_counts >= 9
    power_users = int(power_users_mask.sum())
    power_user_enrollments = int(user_enroll_counts[power_users_mask].sum())

    # Distinct learners table inside the current filter
    unique_learners_df = filtered_master.drop_duplicates(subset=["UserID"])
    avg_age = float(unique_learners_df["Age"].mean()) if not unique_learners_df.empty else 0.0
    median_age = float(unique_learners_df["Age"].median()) if not unique_learners_df.empty else 0.0

    gender_counts = unique_learners_df["Gender"].value_counts(normalize=True) * 100
    female_pct = float(gender_counts.get("Female", 0.0))
    male_pct = float(gender_counts.get("Male", 0.0))

    free_cnt = int((filtered_master["CourseType"] == "Free").sum())
    paid_cnt = int((filtered_master["CourseType"] == "Paid").sum())

    cat_counts = filtered_master["CourseCategory"].value_counts()
    top_cat = str(cat_counts.index[0]) if not cat_counts.empty else "N/A"
    top_cat_share = float(cat_counts.iloc[0] / total_enrollments * 100) if not cat_counts.empty else 0.0

    avg_cat_div = float(filtered_master.groupby("UserID")["CourseCategory"].nunique().mean())
    orphan_cnt = (
        int(filtered_master["IsOrphanRecord"].sum())
        if "IsOrphanRecord" in filtered_master.columns
        else 0
    )

    return {
        "total_enrollments": total_enrollments,
        "unique_user_course_pairs": unique_pairs,
        "active_learners": active_learners,
        "total_registered_users": total_registered_users,
        "learner_activation_pct": round(
            (active_learners / total_registered_users * 100) if total_registered_users else 0.0, 2
        ),
        "avg_courses_per_learner": round(total_enrollments / active_learners, 2),
        "multi_course_learner_pct": round(multi_course_users / active_learners * 100, 2),
        "power_learner_pct": round(power_users / active_learners * 100, 2),
        "power_learner_enrollment_share_pct": round(
            power_user_enrollments / total_enrollments * 100, 2
        ),
        "active_courses": active_courses,
        "total_catalog_courses": total_catalog_courses,
        "catalog_utilization_pct": round(
            (active_courses / total_catalog_courses * 100) if total_catalog_courses else 0.0, 2
        ),
        "free_enrollment_pct": round(free_cnt / total_enrollments * 100, 2),
        "paid_enrollment_pct": round(paid_cnt / total_enrollments * 100, 2),
        "avg_learner_age": round(avg_age, 2),
        "median_learner_age": round(median_age, 1),
        "female_learner_pct": round(female_pct, 2),
        "male_learner_pct": round(male_pct, 2),
        "avg_category_diversity": round(avg_cat_div, 2),
        "top_category": top_cat,
        "top_category_share_pct": round(top_cat_share, 2),
        "orphan_rate_pct": round(orphan_cnt / total_enrollments * 100, 2),
    }
