"""Tests for empty slices, insight generation, and report exports."""

import pandas as pd

from src.data_cleaner import clean_all_datasets
from src.data_integrator import build_enrollments_master
from src.data_loader import load_raw_datasets
from src.eda_engine import compute_crosstab_with_stats, compute_enrollment_trends
from src.insight_generator import generate_evidence_insights
from src.kpi_engine import compute_kpis
from src.report_generator import build_markdown_report
from src.ui_shared import format_insight_html


def test_empty_slice_handling():
    raw = load_raw_datasets()
    cleaned = clean_all_datasets(raw)
    master = build_enrollments_master(cleaned)
    empty_master = master.iloc[0:0].copy()

    kpis = compute_kpis(empty_master, users_df=cleaned["Users"], courses_df=cleaned["Courses"])
    assert kpis["total_enrollments"] == 0
    assert kpis["active_learners"] == 0
    assert kpis["top_category"] == "N/A"

    assert compute_enrollment_trends(empty_master).empty
    _, _, stats = compute_crosstab_with_stats(empty_master, "AgeGroup", "CourseCategory")
    assert stats["valid"] is False

    insights = generate_evidence_insights(empty_master, cleaned["Users"], cleaned["Courses"])
    assert len(insights) == 1
    assert "No enrollment records" in insights[0]


def test_markdown_report_contains_real_numbers():
    raw = load_raw_datasets()
    cleaned = clean_all_datasets(raw)
    master = build_enrollments_master(cleaned)
    md = build_markdown_report(
        master,
        cleaned["Users"],
        cleaned["Courses"],
        {"Age Groups": "All", "Gender": "All"},
    )
    assert "10,000" in md
    assert "3,000" in md
    assert "EduPro Learner Demographics" in md


def test_format_insight_html_removes_double_stars():
    raw_text = "Covers **10,000 enrollments** across **3,000 unique learners**."
    rendered = format_insight_html(raw_text)
    assert "**" not in rendered
    assert "<strong>10,000 enrollments</strong>" in rendered
    assert "<strong>3,000 unique learners</strong>" in rendered
