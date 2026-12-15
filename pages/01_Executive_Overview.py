"""Executive Overview dashboard page."""

import streamlit as st

from src.eda_engine import compute_enrollment_trends, compute_supply_vs_demand
from src.insight_generator import generate_evidence_insights
from src.kpi_engine import compute_kpis
from src.ui_shared import get_pipeline_bundle, guard_empty_slice, render_sidebar_filters
from src.visualizations import plot_monthly_trends, plot_supply_vs_demand

bundle = get_pipeline_bundle()
filtered, _ = render_sidebar_filters(bundle["master"])

st.title("EduPro Learner Intelligence — Executive Overview")
st.caption(
    "Descriptive analytics of learner demographics, course enrollment preferences, and behavioral patterns. "
    "Metrics reflect enrollment transactions only (not course completion)."
)

if guard_empty_slice(filtered):
    st.stop()

kpis = compute_kpis(
    filtered,
    users_df=bundle["cleaned"]["Users"],
    courses_df=bundle["cleaned"]["Courses"],
)

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Enrollment Transactions", f"{kpis['total_enrollments']:,}")
c2.metric("Active Learners", f"{kpis['active_learners']:,}", f"{kpis['learner_activation_pct']}% of base")
c3.metric("Avg. Courses / Learner", f"{kpis['avg_courses_per_learner']}")
c4.metric("Catalog Utilization", f"{kpis['catalog_utilization_pct']}%", f"{kpis['active_courses']}/{kpis['total_catalog_courses']} courses")
c5.metric("Power Learners (9+)", f"{kpis['power_learner_pct']}%", f"{kpis['power_learner_enrollment_share_pct']}% of volume")

c6, c7, c8, c9 = st.columns(4)
c6.metric("Median Learner Age", f"{kpis['median_learner_age']:.0f} yrs", f"Mean: {kpis['avg_learner_age']}")
c7.metric("Gender Split (F / M)", f"{kpis['female_learner_pct']:.1f}% / {kpis['male_learner_pct']:.1f}%")
c8.metric("Free vs. Paid Share", f"{kpis['free_enrollment_pct']:.1f}% Free", f"{kpis['paid_enrollment_pct']:.1f}% Paid")
c9.metric("Top Course Category", kpis["top_category"], f"{kpis['top_category_share_pct']}% share")

st.subheader("Key Evidence-Based Findings (Synced to Active Filters)")
for item in generate_evidence_insights(
    filtered, bundle["cleaned"]["Users"], bundle["cleaned"]["Courses"]
):
    st.markdown(f"<div class='insight-box'>{item}</div>", unsafe_allow_html=True)

col_left, col_right = st.columns(2)
with col_left:
    monthly_df = compute_enrollment_trends(filtered)
    st.plotly_chart(plot_monthly_trends(monthly_df), width="stretch")
with col_right:
    cat_sd = compute_supply_vs_demand(filtered, bundle["cleaned"]["Courses"], "CourseCategory")
    st.plotly_chart(plot_supply_vs_demand(cat_sd, "CourseCategory"), width="stretch")
