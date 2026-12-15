"""Enrollment Analytics dashboard page."""

import plotly.express as px
import streamlit as st

from src.config import PALETTE
from src.eda_engine import compute_course_rankings, compute_enrollment_trends
from src.ui_shared import get_pipeline_bundle, guard_empty_slice, render_sidebar_filters
from src.visualizations import plot_course_rankings, plot_monthly_trends

bundle = get_pipeline_bundle()
filtered, _ = render_sidebar_filters(bundle["master"])

st.title("Enrollment Analytics")
st.caption("Temporal enrollment volume, demographic transaction distribution, and course rankings.")

if guard_empty_slice(filtered):
    st.stop()

monthly_df = compute_enrollment_trends(filtered)
st.plotly_chart(plot_monthly_trends(monthly_df), width="stretch")

col1, col2 = st.columns(2)
with col1:
    age_tx = (
        filtered.groupby("AgeGroup", as_index=False)["TransactionID"]
        .count()
        .rename(columns={"TransactionID": "Enrollments"})
    )
    fig_age_tx = px.bar(
        age_tx,
        x="AgeGroup",
        y="Enrollments",
        text="Enrollments",
        color_discrete_sequence=[PALETTE["primary"]],
        title="Enrollment Transactions by Age Cohort",
    )
    fig_age_tx.update_traces(textposition="outside")
    fig_age_tx.update_layout(plot_bgcolor="white", paper_bgcolor="white")
    st.plotly_chart(fig_age_tx, width="stretch")

with col2:
    gen_tx = (
        filtered.groupby("Gender", as_index=False)["TransactionID"]
        .count()
        .rename(columns={"TransactionID": "Enrollments"})
    )
    fig_gen_tx = px.bar(
        gen_tx,
        x="Gender",
        y="Enrollments",
        text="Enrollments",
        color="Gender",
        color_discrete_map={"Female": PALETTE["female"], "Male": PALETTE["male"]},
        title="Enrollment Transactions by Gender",
    )
    fig_gen_tx.update_traces(textposition="outside", showlegend=False)
    fig_gen_tx.update_layout(plot_bgcolor="white", paper_bgcolor="white")
    st.plotly_chart(fig_gen_tx, width="stretch")

rankings = compute_course_rankings(filtered, bundle["cleaned"]["Courses"])
top_n = st.slider("Number of Top/Bottom Courses to Display", min_value=5, max_value=20, value=10)

r1, r2 = st.columns(2)
with r1:
    st.plotly_chart(plot_course_rankings(rankings, top_n=top_n, ascending=False), width="stretch")
with r2:
    st.plotly_chart(plot_course_rankings(rankings, top_n=top_n, ascending=True), width="stretch")

st.subheader("Full Course Enrollment Table (Keyed by CourseID)")
st.dataframe(
    rankings[
        [
            "CourseID",
            "CourseDisplayName",
            "CourseCategory",
            "CourseType",
            "CourseLevel",
            "Enrollments",
            "UniqueLearners",
            "SharePct",
        ]
    ],
    width="stretch",
    hide_index=True,
)
