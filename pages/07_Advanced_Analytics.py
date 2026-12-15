"""Advanced Analytics dashboard page: Co-enrollment Affinity, Diversity, and Operational Context."""

import plotly.express as px
import streamlit as st

from src.config import PALETTE
from src.eda_engine import compute_category_cooccurrence
from src.insight_generator import generate_evidence_insights
from src.ui_shared import get_pipeline_bundle, guard_empty_slice, render_sidebar_filters
from src.visualizations import plot_cooccurrence_heatmap

bundle = get_pipeline_bundle()
filtered, _ = render_sidebar_filters(bundle["master"])

st.title("Advanced Analytics & Course Affinity")
st.caption("Cross-category co-enrollment matrix, dynamic insight engine, and dataset context.")

if guard_empty_slice(filtered):
    st.stop()

cooc = compute_category_cooccurrence(filtered)
st.plotly_chart(plot_cooccurrence_heatmap(cooc), width="stretch")

st.subheader("Dynamic Evidence-Based Insight Engine")
for bullet in generate_evidence_insights(
    filtered, bundle["cleaned"]["Users"], bundle["cleaned"]["Courses"]
):
    st.markdown(f"<div class='insight-box'>{bullet}</div>", unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    pm = (
        filtered["PaymentMethod"]
        .value_counts()
        .rename_axis("PaymentMethod")
        .reset_index(name="Transactions")
    )
    fig_pm = px.bar(
        pm,
        x="PaymentMethod",
        y="Transactions",
        text="Transactions",
        color_discrete_sequence=[PALETTE["secondary"]],
        title="Transaction Distribution by Payment Method (Descriptive Context)",
    )
    fig_pm.update_traces(textposition="outside")
    fig_pm.update_layout(plot_bgcolor="white", paper_bgcolor="white")
    st.plotly_chart(fig_pm, width="stretch")

with col2:
    exp_match_df = (
        filtered["IsTeacherExpertiseMatch"]
        .map({True: "Expertise Matches Category", False: "Cross-Domain Assignment"})
        .value_counts()
        .rename_axis("Alignment")
        .reset_index(name="Transactions")
    )
    fig_exp = px.pie(
        exp_match_df,
        names="Alignment",
        values="Transactions",
        hole=0.5,
        color_discrete_sequence=[PALETTE["secondary"], PALETTE["accent"]],
        title="Teacher Expertise vs. Course Category Alignment",
    )
    st.plotly_chart(fig_exp, width="stretch")
