"""Tests for data quality, cleaning, and relational integration."""

from src.data_cleaner import clean_all_datasets
from src.data_integrator import build_enrollments_master, build_learner_profiles
from src.data_loader import load_raw_datasets
from src.data_validator import run_full_quality_audit


def test_full_quality_audit_matches_verified_counts():
    raw = load_raw_datasets()
    audit = run_full_quality_audit(raw)
    summary = audit["sheet_summary"].set_index("Sheet")

    assert summary.loc["Users", "Rows"] == 3000
    assert summary.loc["Teachers", "Rows"] == 60
    assert summary.loc["Courses", "Rows"] == 60
    assert summary.loc["Transactions", "Rows"] == 10000
    assert summary["TotalMissing"].sum() == 0
    assert summary["PKDuplicates"].sum() == 0

    integ = audit["integrity_summary"]
    assert integ["OrphanUserTransactions"] == 0
    assert integ["OrphanCourseTransactions"] == 0
    assert integ["OrphanTeacherTransactions"] == 0
    assert integ["PriceAmountMismatches"] == 0
    assert integ["DuplicateCourseNameRows"] == 4


def test_relational_integration_preserves_rows_and_disambiguates_courses():
    raw = load_raw_datasets()
    cleaned = clean_all_datasets(raw)
    master = build_enrollments_master(cleaned)

    assert len(master) == len(raw["Transactions"]) == 10000
    assert master["IsOrphanRecord"].sum() == 0
    assert master["CourseDisplayName"].nunique() == 60
    assert master["CourseID"].nunique() == 60

    profiles = build_learner_profiles(cleaned["Users"], master)
    assert len(profiles) == 3000
    assert profiles["TotalEnrollments"].sum() == 10000
    assert set(profiles["AgeGroup"].unique()) == {"15-19", "20-24", "25-29", "30-35"}
