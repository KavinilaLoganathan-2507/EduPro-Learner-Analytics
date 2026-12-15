"""Deterministic, evidence-based textual insight generator synced to active filters."""

from typing import List
import pandas as pd

from src.eda_engine import compute_crosstab_with_stats, compute_pareto_concentration, compute_supply_vs_demand
from src.kpi_engine import compute_kpis


def generate_evidence_insights(
    filtered_master: pd.DataFrame,
    users_df: pd.DataFrame,
    courses_df: pd.DataFrame,
) -> List[str]:
    """Generate concise, strictly computed analytical takeaways for the active slice."""
    if filtered_master.empty:
        return [
            "No enrollment records match the active filter combination. Broaden at least one filter to view insights."
        ]

    kpis = compute_kpis(filtered_master, users_df=users_df, courses_df=courses_df)
    pareto = compute_pareto_concentration(filtered_master)
    cat_sd = compute_supply_vs_demand(filtered_master, courses_df, "CourseCategory")
    lvl_sd = compute_supply_vs_demand(filtered_master, courses_df, "CourseLevel")
    _, _, age_cat_stats = compute_crosstab_with_stats(filtered_master, "AgeGroup", "CourseCategory")
    _, _, gen_cat_stats = compute_crosstab_with_stats(filtered_master, "Gender", "CourseCategory")

    insights: List[str] = []

    # 1. Scale & Demographic composition
    insights.append(
        f"The selected slice covers **{kpis['total_enrollments']:,} enrollments** across "
        f"**{kpis['active_learners']:,} unique learners** (avg **{kpis['avg_courses_per_learner']}** courses/learner; "
        f"median age **{kpis['median_learner_age']:.0f}**, **{kpis['female_learner_pct']:.1f}% Female** / **{kpis['male_learner_pct']:.1f}% Male**)."
    )

    # 2. Concentration & Power learners
    if kpis["power_learner_pct"] > 0:
        insights.append(
            f"Enrollment activity is highly concentrated: **{kpis['power_learner_pct']:.1f}%** of active learners "
            f"(enrolled in 9+ courses) account for **{kpis['power_learner_enrollment_share_pct']:.1f}%** of all enrollments "
            f"(top 20% of learners generate **{pareto['top_20_pct_share']:.1f}%** of volume; Gini = **{pareto['gini']:.3f}**)."
        )
    else:
        insights.append(
            f"Within this filtered slice, **{kpis['multi_course_learner_pct']:.1f}%** of active learners enrolled in 2+ courses "
            f"(top 20% generate **{pareto['top_20_pct_share']:.1f}%** of volume)."
        )

    # 3. Category & Level demand vs supply
    if not cat_sd.empty:
        top_cat = cat_sd.iloc[0]
        bot_cat = cat_sd.iloc[-1]
        insights.append(
            f"**{top_cat['CourseCategory']}** leads enrollment demand with **{int(top_cat['Enrollments']):,}** enrollments "
            f"(**{top_cat['DemandSharePct']:.1f}%** demand vs. **{top_cat['SupplySharePct']:.1f}%** catalog supply), "
            f"whereas **{bot_cat['CourseCategory']}** has the lowest demand (**{int(bot_cat['Enrollments']):,}** enrollments, "
            f"**{bot_cat['DemandSharePct']:.1f}%**)."
        )

    if not lvl_sd.empty:
        top_lvl = lvl_sd.iloc[0]
        insights.append(
            f"By difficulty level, **{top_lvl['CourseLevel']}** attracts the largest share (**{top_lvl['DemandSharePct']:.1f}%** "
            f"of enrollments vs. **{top_lvl['SupplySharePct']:.1f}%** of offered courses); Free courses account for "
            f"**{kpis['free_enrollment_pct']:.1f}%** of enrollments vs. **{kpis['paid_enrollment_pct']:.1f}%** Paid."
        )

    # 4. Demographic independence tests
    if age_cat_stats.get("valid"):
        sig_text = (
            "statistically significant variation"
            if age_cat_stats["significant_at_05"]
            else "no statistically significant difference (broadly uniform preference)"
        )
        insights.append(
            f"Across age groups and course categories, Chi-square testing indicates **{sig_text}** "
            f"(χ² = {age_cat_stats['chi2']:.2f}, p = {age_cat_stats['p_value']:.4f}, Cramér's V = {age_cat_stats['cramers_v']:.3f})."
        )

    if gen_cat_stats.get("valid"):
        sig_text = (
            "statistically significant variation"
            if gen_cat_stats["significant_at_05"]
            else "no statistically significant gender divergence"
        )
        insights.append(
            f"Across gender and course categories, Chi-square testing indicates **{sig_text}** "
            f"(χ² = {gen_cat_stats['chi2']:.2f}, p = {gen_cat_stats['p_value']:.4f}, Cramér's V = {gen_cat_stats['cramers_v']:.3f})."
        )

    return insights
