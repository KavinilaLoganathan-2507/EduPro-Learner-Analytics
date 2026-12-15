"""Downloadable analytical summary and Markdown brief builders."""

from typing import Dict, List
import pandas as pd

from src.eda_engine import compute_supply_vs_demand
from src.insight_generator import generate_evidence_insights
from src.kpi_engine import compute_kpis


def build_summary_metrics_df(kpis: Dict[str, object]) -> pd.DataFrame:
    """Convert KPI dictionary into a clean two-column exportable DataFrame."""
    rows = [{"Metric": k, "Value": v} for k, v in kpis.items()]
    return pd.DataFrame(rows)


def _df_to_markdown(df: pd.DataFrame) -> str:
    if df.empty:
        return "No records."
    cols = list(df.columns)
    header = "| " + " | ".join(str(c) for c in cols) + " |"
    sep = "| " + " | ".join("---" for _ in cols) + " |"
    rows = [
        "| " + " | ".join(str(val) for val in row) + " |"
        for row in df.itertuples(index=False, name=None)
    ]
    return "\n".join([header, sep, *rows])


def build_markdown_report(
    filtered_master: pd.DataFrame,
    users_df: pd.DataFrame,
    courses_df: pd.DataFrame,
    active_filters: Dict[str, str],
) -> str:
    """Create a downloadable, evidence-only Markdown analytical summary for stakeholders."""
    kpis = compute_kpis(filtered_master, users_df=users_df, courses_df=courses_df)
    insights: List[str] = generate_evidence_insights(filtered_master, users_df, courses_df)
    cat_sd = compute_supply_vs_demand(filtered_master, courses_df, "CourseCategory")
    lvl_sd = compute_supply_vs_demand(filtered_master, courses_df, "CourseLevel")

    filter_lines = "\n".join(f"- **{k}:** {v}" for k, v in active_filters.items())
    insight_lines = "\n".join(f"- {item}" for item in insights)

    cat_table = _df_to_markdown(
        cat_sd[["CourseCategory", "CourseCount", "Enrollments", "DemandSharePct", "SupplySharePct"]]
    ) if not cat_sd.empty else "No category records."
    lvl_table = _df_to_markdown(
        lvl_sd[["CourseLevel", "CourseCount", "Enrollments", "DemandSharePct", "SupplySharePct"]]
    ) if not lvl_sd.empty else "No level records."

    return f"""# EduPro Learner Demographics & Enrollment Summary Report

## Active Filter Scope
{filter_lines}

## Key Performance Indicators
- **Total Enrollments:** {kpis['total_enrollments']:,}
- **Active Learners:** {kpis['active_learners']:,} (of {kpis['total_registered_users']:,} registered)
- **Avg. Courses per Active Learner:** {kpis['avg_courses_per_learner']}
- **Power Learners (9+ courses):** {kpis['power_learner_pct']}% of learners ({kpis['power_learner_enrollment_share_pct']}% of enrollments)
- **Catalog Utilization:** {kpis['active_courses']} / {kpis['total_catalog_courses']} courses ({kpis['catalog_utilization_pct']}%)
- **Gender Split (Active Learners):** {kpis['female_learner_pct']}% Female | {kpis['male_learner_pct']}% Male
- **Free vs. Paid Enrollments:** {kpis['free_enrollment_pct']}% Free | {kpis['paid_enrollment_pct']}% Paid

## Evidence-Based Insights
{insight_lines}

## Category Demand vs. Catalog Supply
{cat_table}

## Level Demand vs. Catalog Supply
{lvl_table}
"""
