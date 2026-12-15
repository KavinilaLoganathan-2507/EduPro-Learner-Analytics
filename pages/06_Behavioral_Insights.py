"""Behavioral Insights dashboard page."""

import plotly.express as px
import streamlit as st

from src.config import PALETTE
from src.eda_engine import compute_pareto_concentration
from src.ui_shared import get_pipeline_bundle, guard_empty_slice, render_sidebar_filters
from src.visualizations import plot_courses_per_learner_dist, plot_lorenz_curve

bundle = get_pipeline_bundle()
filtered, _ = render_sidebar_filters(bundle["master"])

st.title("Learner Behavioral Insights")
st.caption(
    "Courses enrolled per learner, Pareto concentration, category diversity, and level progression patterns."
)

if guard_empty_slice(filtered):
    st.stop()

pareto = compute_pareto_concentration(filtered)
active_user_ids = set(filtered["UserID"].unique())
profiles = bundle["profiles"][bundle["profiles"]["UserID"].isin(active_user_ids)].copy()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Top 10% Learner Volume Share", f"{pareto['top_10_pct_share']:.1f}%")
c2.metric("Top 20% Learner Volume Share", f"{pareto['top_20_pct_share']:.1f}%")
c3.metric("Enrollment Gini Coefficient", f"{pareto['gini']:.3f}")
c4.metric("Avg. Categories / Learner", f"{filtered.groupby('UserID')['CourseCategory'].nunique().mean():.2f}")

col1, col2 = st.columns(2)
with col1:
    st.plotly_chart(plot_courses_per_learner_dist(pareto["distribution"]), width="stretch")
with col2:
    st.plotly_chart(plot_lorenz_curve(pareto["lorenz_df"]), width="stretch")

col3, col4 = st.columns(2)
with col3:
    cat_div = (
        filtered.groupby("UserID")["CourseCategory"]
        .nunique()
        .value_counts()
        .sort_index()
        .rename_axis("DistinctCategories")
        .reset_index(name="Learners")
    )
    fig_div = px.bar(
        cat_div,
        x="DistinctCategories",
        y="Learners",
        text="Learners",
        color_discrete_sequence=[PALETTE["primary"]],
        title="Category Diversity per Learner (Distinct Categories Enrolled)",
    )
    fig_div.update_traces(textposition="outside")
    fig_div.update_layout(plot_bgcolor="white", paper_bgcolor="white")
    st.plotly_chart(fig_div, width="stretch")

with col4:
    lvl_mix = (
        filtered.groupby("UserID")["CourseLevel"]
        .nunique()
        .value_counts()
        .sort_index()
        .rename_axis("DistinctLevels")
        .reset_index(name="Learners")
    )
    fig_lvl = px.bar(
        lvl_mix,
        x="DistinctLevels",
        y="Learners",
        text="Learners",
        color_discrete_sequence=[PALETTE["accent"]],
        title="Difficulty Level Breadth per Learner (1 = Single Level, 3 = All Levels)",
    )
    fig_lvl.update_traces(textposition="outside")
    fig_lvl.update_layout(plot_bgcolor="white", paper_bgcolor="white")
    st.plotly_chart(fig_lvl, width="stretch")

st.subheader("Activity Tier Comparison: Standard vs. Power Learners")
tier_agg = (
    profiles.groupby("ActivityTier", as_index=False)
    .agg(
        Learners=("UserID", "count"),
        MeanAge=("Age", "mean"),
        FemalePct=("Gender", lambda s: (s == "Female").mean() * 100),
        MeanEnrollments=("TotalEnrollments", "mean"),
        MeanCategories=("DistinctCategories", "mean"),
        MeanFreeSharePct=("FreeShare", lambda s: s.mean() * 100),
    )
    .round(2)
)
st.dataframe(tier_agg, width="stretch", hide_index=True)
