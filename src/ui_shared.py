"""Shared Streamlit state, cached data pipeline, styling, and sidebar filters."""

from typing import Any, Dict, Tuple
import pandas as pd
import streamlit as st

from src.config import AGE_SHORT_LABELS, COURSE_LEVEL_ORDER, COURSE_TYPE_ORDER
from src.data_cleaner import clean_all_datasets
from src.data_integrator import build_enrollments_master, build_learner_profiles
from src.data_loader import load_raw_datasets
from src.data_validator import run_full_quality_audit
from src.segmentation import assign_learner_personas


def inject_custom_css() -> None:
    """Apply clean, consistent spacing and KPI card styling across pages."""
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2rem;
        }
        div[data-testid="stMetric"] {
            background-color: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            padding: 12px 16px;
        }
        div[data-testid="stMetricValue"] {
            font-size: 1.45rem;
            color: #0F172A;
        }
        .insight-box {
            background-color: #EFF6FF;
            border-left: 4px solid #1E3A8A;
            padding: 12px 16px;
            border-radius: 6px;
            margin-bottom: 0.75rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner="Loading and validating EduPro dataset...")
def get_pipeline_bundle() -> Dict[str, Any]:
    """Load, audit, clean, integrate, and segment the EduPro dataset once per session."""
    raw = load_raw_datasets()
    audit = run_full_quality_audit(raw)
    cleaned = clean_all_datasets(raw)
    master = build_enrollments_master(cleaned)
    profiles = build_learner_profiles(cleaned["Users"], master)
    persona_res = assign_learner_personas(profiles)
    return {
        "raw": raw,
        "audit": audit,
        "cleaned": cleaned,
        "master": master,
        "profiles": persona_res["clustered_profiles"],
        "persona_res": persona_res,
    }


def render_sidebar_filters(master_df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, str]]:
    """Render persistent global filters in the sidebar and return filtered master DataFrame."""
    st.sidebar.header("Global Analytical Filters")

    age_options = [g for g in AGE_SHORT_LABELS if g in master_df["AgeGroup"].unique()]
    gender_options = sorted(master_df["Gender"].dropna().unique().tolist())
    category_options = sorted(master_df["CourseCategory"].dropna().unique().tolist())
    type_options = [t for t in COURSE_TYPE_ORDER if t in master_df["CourseType"].unique()]
    level_options = [l for l in COURSE_LEVEL_ORDER if l in master_df["CourseLevel"].unique()]

    min_date = master_df["TransactionDate"].min().date()
    max_date = master_df["TransactionDate"].max().date()

    sel_ages = st.sidebar.multiselect(
        "Age Group", options=age_options, default=age_options, key="flt_age"
    )
    sel_genders = st.sidebar.multiselect(
        "Gender", options=gender_options, default=gender_options, key="flt_gender"
    )
    sel_categories = st.sidebar.multiselect(
        "Course Category", options=category_options, default=category_options, key="flt_cat"
    )
    sel_types = st.sidebar.multiselect(
        "Course Type", options=type_options, default=type_options, key="flt_type"
    )
    sel_levels = st.sidebar.multiselect(
        "Course Level", options=level_options, default=level_options, key="flt_level"
    )
    sel_dates = st.sidebar.date_input(
        "Transaction Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key="flt_dates",
    )

    if isinstance(sel_dates, tuple) and len(sel_dates) == 2:
        start_d, end_d = sel_dates
    else:
        start_d, end_d = min_date, max_date

    mask = (
        master_df["AgeGroup"].isin(sel_ages)
        & master_df["Gender"].isin(sel_genders)
        & master_df["CourseCategory"].isin(sel_categories)
        & master_df["CourseType"].isin(sel_types)
        & master_df["CourseLevel"].isin(sel_levels)
        & (master_df["TransactionDate"].dt.date >= start_d)
        & (master_df["TransactionDate"].dt.date <= end_d)
    )
    filtered = master_df.loc[mask].copy()

    st.sidebar.markdown("---")
    st.sidebar.metric("Filtered Enrollments", f"{len(filtered):,} / {len(master_df):,}")
    st.sidebar.metric("Filtered Active Learners", f"{filtered['UserID'].nunique():,}")

    active_filters = {
        "Age Groups": ", ".join(sel_ages) if sel_ages else "None",
        "Gender": ", ".join(sel_genders) if sel_genders else "None",
        "Course Categories": f"{len(sel_categories)} of {len(category_options)} selected",
        "Course Type": ", ".join(sel_types) if sel_types else "None",
        "Course Level": ", ".join(sel_levels) if sel_levels else "None",
        "Date Range": f"{start_d} to {end_d}",
    }
    return filtered, active_filters


def guard_empty_slice(df: pd.DataFrame) -> bool:
    """Display a clean warning banner if no rows match the active filter."""
    if df.empty:
        st.warning(
            "No enrollment records match your current sidebar filter selection. "
            "Please broaden one or more filters to view charts and metrics."
        )
        return True
    return False
