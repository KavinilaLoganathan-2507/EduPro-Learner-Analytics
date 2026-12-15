"""Tests for KPI calculations, EDA metrics, and clustering feasibility."""

import pandas as pd

from src.data_cleaner import clean_all_datasets
from src.data_integrator import build_enrollments_master, build_learner_profiles
from src.data_loader import load_raw_datasets
from src.eda_engine import compute_pareto_concentration, compute_supply_vs_demand
from src.kpi_engine import compute_kpis
from src.segmentation import assign_learner_personas


def test_kpis_on_full_dataset():
    raw = load_raw_datasets()
    cleaned = clean_all_datasets(raw)
    master = build_enrollments_master(cleaned)
    kpis = compute_kpis(master, users_df=cleaned["Users"], courses_df=cleaned["Courses"])

    assert kpis["total_enrollments"] == 10000
    assert kpis["unique_user_course_pairs"] == 10000
    assert kpis["active_learners"] == 3000
    assert kpis["learner_activation_pct"] == 100.0
    assert kpis["catalog_utilization_pct"] == 100.0
    assert round(kpis["free_enrollment_pct"] + kpis["paid_enrollment_pct"], 2) == 100.0
    assert kpis["orphan_rate_pct"] == 0.0


def test_kpis_synthetic_exact_math():
    users = pd.DataFrame({"UserID": ["U1", "U2", "U3"], "Age": [20, 24, 30], "Gender": ["Female", "Male", "Female"]})
    courses = pd.DataFrame(
        {
            "CourseID": ["C1", "C2", "C3"],
            "CourseCategory": ["Data", "Data", "Design"],
            "CourseType": ["Free", "Paid", "Free"],
            "CourseLevel": ["Beginner", "Advanced", "Beginner"],
        }
    )
    master = pd.DataFrame(
        {
            "TransactionID": ["T1", "T2", "T3"],
            "UserID": ["U1", "U1", "U2"],
            "CourseID": ["C1", "C2", "C1"],
            "Age": [20, 20, 24],
            "Gender": ["Female", "Female", "Male"],
            "CourseCategory": ["Data", "Data", "Data"],
            "CourseType": ["Free", "Paid", "Free"],
            "CourseLevel": ["Beginner", "Advanced", "Beginner"],
            "IsOrphanRecord": [False, False, False],
        }
    )
    kpis = compute_kpis(master, users_df=users, courses_df=courses)
    assert kpis["total_enrollments"] == 3
    assert kpis["active_learners"] == 2
    assert kpis["learner_activation_pct"] == 66.67
    assert kpis["avg_courses_per_learner"] == 1.5
    assert kpis["multi_course_learner_pct"] == 50.0
    assert kpis["catalog_utilization_pct"] == 66.67


def test_pareto_and_segmentation_on_real_data():
    raw = load_raw_datasets()
    cleaned = clean_all_datasets(raw)
    master = build_enrollments_master(cleaned)
    profiles = build_learner_profiles(cleaned["Users"], master)

    pareto = compute_pareto_concentration(master)
    assert pareto["top_20_pct_share"] > 60.0
    assert 0.0 < pareto["gini"] < 1.0

    sd = compute_supply_vs_demand(master, cleaned["Courses"], "CourseCategory")
    assert sd["CourseCount"].sum() == 60
    assert sd["Enrollments"].sum() == 10000

    persona_res = assign_learner_personas(profiles)
    assert len(persona_res["clustered_profiles"]) == 3000
    assert persona_res["best_silhouette"] > 0.0
