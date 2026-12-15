"""Learner Demographics dashboard page."""

import streamlit as st

from src.eda_engine import compute_demographic_summary
from src.ui_shared import get_pipeline_bundle, guard_empty_slice, render_sidebar_filters
from src.visualizations import (
    plot_age_distribution,
    plot_age_group_bar,
    plot_gender_donut,
    plot_normalized_heatmap,
)

bundle = get_pipeline_bundle()
filtered, _ = render_sidebar_filters(bundle["master"])

st.title("Learner Demographics Analysis")
st.caption("Age distribution, age cohort breakdown, and gender composition across unique active learners.")

if guard_empty_slice(filtered):
    st.stop()

learners = filtered.drop_duplicates(subset=["UserID"]).copy()
demo = compute_demographic_summary(filtered)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Unique Learners", f"{len(learners):,}")
c2.metric("Age Range", f"{int(learners['Age'].min())} - {int(learners['Age'].max())} yrs")
c3.metric("Mean / Median Age", f"{learners['Age'].mean():.2f} / {learners['Age'].median():.1f}")
c4.metric("Age Std. Dev.", f"{learners['Age'].std():.2f}")

col1, col2 = st.columns(2)
with col1:
    st.plotly_chart(plot_age_distribution(learners), width="stretch")
with col2:
    st.plotly_chart(plot_age_group_bar(demo["age_group"]), width="stretch")

col3, col4 = st.columns(2)
with col3:
    st.plotly_chart(plot_gender_donut(demo["gender"]), width="stretch")
with col4:
    axg = demo["age_x_gender"]
    axg_pct = axg.div(axg.sum(axis=1), axis=0).mul(100).round(2) if not axg.empty else axg
    st.plotly_chart(
        plot_normalized_heatmap(
            axg_pct,
            "Gender Share (%) Within Each Age Cohort",
            x_label="Gender",
            y_label="Age Cohort",
        ),
        width="stretch",
    )

st.subheader("Demographic Breakdown Tables")
t1, t2 = st.columns(2)
with t1:
    st.dataframe(demo["age_group"], width="stretch", hide_index=True)
with t2:
    st.dataframe(demo["age_x_gender"].reset_index(), width="stretch", hide_index=True)
