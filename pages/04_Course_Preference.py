"""Course Preference Analysis dashboard page."""

import streamlit as st

from src.eda_engine import compute_crosstab_with_stats, compute_supply_vs_demand
from src.ui_shared import get_pipeline_bundle, guard_empty_slice, render_sidebar_filters
from src.visualizations import plot_normalized_heatmap, plot_supply_vs_demand

bundle = get_pipeline_bundle()
filtered, _ = render_sidebar_filters(bundle["master"])

st.title("Course Preference & Demographic Affinity Analysis")
st.caption("Supply vs. demand across categories, types, and levels, plus cross-demographic Chi-square checks.")

if guard_empty_slice(filtered):
    st.stop()

courses_df = bundle["cleaned"]["Courses"]

tab1, tab2, tab3 = st.tabs(["Supply vs. Demand", "Demographic Heatmaps", "Statistical Independence"])

with tab1:
    dim = st.radio(
        "Select Catalog Dimension",
        options=["CourseCategory", "CourseType", "CourseLevel"],
        horizontal=True,
    )
    sd_df = compute_supply_vs_demand(filtered, courses_df, dim)
    st.plotly_chart(plot_supply_vs_demand(sd_df, dim), width="stretch")
    st.dataframe(sd_df, width="stretch", hide_index=True)

with tab2:
    _, age_cat_pct, age_cat_stats = compute_crosstab_with_stats(filtered, "AgeGroup", "CourseCategory")
    st.plotly_chart(
        plot_normalized_heatmap(
            age_cat_pct,
            "Age Cohort vs. Course Category (Row-Normalized Share %)",
            x_label="Course Category",
            y_label="Age Cohort",
            height=420,
        ),
        width="stretch",
    )

    col1, col2 = st.columns(2)
    with col1:
        _, gen_cat_pct, gen_cat_stats = compute_crosstab_with_stats(filtered, "Gender", "CourseCategory")
        st.plotly_chart(
            plot_normalized_heatmap(
                gen_cat_pct,
                "Gender vs. Course Category (Row Share %)",
                x_label="Course Category",
                y_label="Gender",
                height=360,
            ),
            width="stretch",
        )
    with col2:
        _, age_lvl_pct, age_lvl_stats = compute_crosstab_with_stats(filtered, "AgeGroup", "CourseLevel")
        st.plotly_chart(
            plot_normalized_heatmap(
                age_lvl_pct,
                "Age Cohort vs. Course Level (Row Share %)",
                x_label="Course Level",
                y_label="Age Cohort",
                height=360,
            ),
            width="stretch",
        )

with tab3:
    _, _, s1 = compute_crosstab_with_stats(filtered, "AgeGroup", "CourseCategory")
    _, _, s2 = compute_crosstab_with_stats(filtered, "Gender", "CourseCategory")
    _, _, s3 = compute_crosstab_with_stats(filtered, "AgeGroup", "CourseLevel")
    _, _, s4 = compute_crosstab_with_stats(filtered, "Gender", "CourseLevel")

    st.markdown("Chi-square tests evaluate whether enrollment preferences vary significantly across demographic groups.")
    stat_rows = []
    for label, s in [
        ("Age Group × Course Category", s1),
        ("Gender × Course Category", s2),
        ("Age Group × Course Level", s3),
        ("Gender × Course Level", s4),
    ]:
        if s.get("valid"):
            stat_rows.append(
                {
                    "Relationship": label,
                    "Chi2": s["chi2"],
                    "DoF": s["dof"],
                    "p-value": round(s["p_value"], 5),
                    "Cramers V": s["cramers_v"],
                    "Significant (p < 0.05)": "Yes" if s["significant_at_05"] else "No",
                }
            )
    st.dataframe(stat_rows, width="stretch", hide_index=True)
