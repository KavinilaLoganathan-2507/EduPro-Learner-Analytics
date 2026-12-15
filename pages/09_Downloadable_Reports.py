"""Downloadable Analytical & Summary Reports page."""

import streamlit as st

from src.kpi_engine import compute_kpis
from src.report_generator import build_markdown_report, build_summary_metrics_df
from src.ui_shared import get_pipeline_bundle, guard_empty_slice, render_sidebar_filters

bundle = get_pipeline_bundle()
filtered, active_filters = render_sidebar_filters(bundle["master"])

st.title("Downloadable Analytical Reports")
st.caption("Export filtered enrollment data, computed KPIs, and stakeholder-ready Markdown summaries.")

if guard_empty_slice(filtered):
    st.stop()

kpis = compute_kpis(
    filtered,
    users_df=bundle["cleaned"]["Users"],
    courses_df=bundle["cleaned"]["Courses"],
)
kpi_df = build_summary_metrics_df(kpis)
md_report = build_markdown_report(
    filtered,
    bundle["cleaned"]["Users"],
    bundle["cleaned"]["Courses"],
    active_filters,
)

col1, col2, col3 = st.columns(3)
with col1:
    st.download_button(
        label="Download Filtered Enrollments (CSV)",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="edupro_filtered_enrollments.csv",
        mime="text/csv",
        width="stretch",
    )
with col2:
    st.download_button(
        label="Download KPI Summary (CSV)",
        data=kpi_df.to_csv(index=False).encode("utf-8"),
        file_name="edupro_kpi_summary.csv",
        mime="text/csv",
        width="stretch",
    )
with col3:
    st.download_button(
        label="Download Stakeholder Brief (Markdown)",
        data=md_report.encode("utf-8"),
        file_name="edupro_stakeholder_brief.md",
        mime="text/markdown",
        width="stretch",
    )

st.subheader("Live Preview: Stakeholder Brief")
st.markdown(md_report)

st.subheader("Filtered Dataset Preview (First 100 Rows)")
st.dataframe(filtered.head(100), width="stretch", hide_index=True)
