"""Reusable Plotly visualization builders for the EduPro analytics dashboard."""

from typing import Optional
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.config import AGE_SHORT_LABELS, COURSE_LEVEL_ORDER, PALETTE


def apply_chart_theme(fig: go.Figure, title: str, height: int = 400) -> go.Figure:
    """Apply consistent executive light-theme typography, surfaces, and gridlines."""
    fig.update_layout(
        template="plotly_white",
        title=dict(
            text=title,
            font=dict(family="Plus Jakarta Sans, Inter, Segoe UI, sans-serif", size=16, color=PALETTE["text"]),
            x=0.01,
            xanchor="left",
        ),
        height=height,
        margin=dict(l=32, r=24, t=60, b=40),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="Inter, Segoe UI, sans-serif", size=12, color="#334155"),
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor="#CBD5E1", font_color=PALETTE["text"]),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(color="#334155", size=11),
        ),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor="#CBD5E1",
        tickfont=dict(color="#475569"),
        title_font=dict(color="#334155"),
    )
    fig.update_yaxes(
        gridcolor="#E2E8F0",
        linecolor="#CBD5E1",
        tickfont=dict(color="#475569"),
        title_font=dict(color="#334155"),
    )
    return fig


def _apply_clean_layout(fig: go.Figure, title: str, height: int = 400) -> go.Figure:
    return apply_chart_theme(fig, title, height=height)


def plot_age_distribution(learners_df: pd.DataFrame) -> go.Figure:
    fig = px.histogram(
        learners_df,
        x="Age",
        nbins=21,
        color_discrete_sequence=[PALETTE["primary"]],
        marginal="box",
        labels={"Age": "Learner Age (Years)", "count": "Unique Learners"},
    )
    return _apply_clean_layout(fig, "Learner Age Distribution (Unique Learners)")


def plot_age_group_bar(age_group_df: pd.DataFrame) -> go.Figure:
    fig = px.bar(
        age_group_df,
        x="AgeGroup",
        y="Learners",
        text="SharePct",
        color="AgeGroup",
        color_discrete_sequence=PALETTE["categorical"],
        labels={"AgeGroup": "Age Cohort", "Learners": "Unique Learners"},
    )
    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside", showlegend=False)
    fig.update_yaxes(range=[0, age_group_df["Learners"].max() * 1.18 if not age_group_df.empty else 10])
    return _apply_clean_layout(fig, "Learners by Age Cohort")


def plot_gender_donut(gender_df: pd.DataFrame) -> go.Figure:
    color_map = {"Female": PALETTE["female"], "Male": PALETTE["male"]}
    fig = px.pie(
        gender_df,
        names="Gender",
        values="Learners",
        hole=0.52,
        color="Gender",
        color_discrete_map=color_map,
    )
    fig.update_traces(textinfo="label+percent+value", textposition="outside")
    return _apply_clean_layout(fig, "Learner Gender Composition")


def plot_monthly_trends(monthly_df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=monthly_df["TransactionMonth"],
            y=monthly_df["Enrollments"],
            mode="lines+markers+text",
            text=monthly_df["Enrollments"],
            textposition="top center",
            name="Enrollments",
            line=dict(color=PALETTE["primary"], width=3),
            marker=dict(size=8),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=monthly_df["TransactionMonth"],
            y=monthly_df["ActiveLearners"],
            mode="lines+markers",
            name="Active Learners",
            line=dict(color=PALETTE["secondary"], width=2, dash="dash"),
            marker=dict(size=6),
        )
    )
    return _apply_clean_layout(fig, "Monthly Enrollment Volume & Active Learners (2025)")


def plot_course_rankings(course_rank_df: pd.DataFrame, top_n: int = 10, ascending: bool = False) -> go.Figure:
    subset = (
        course_rank_df.sort_values("Enrollments", ascending=ascending)
        .head(top_n)
        .sort_values("Enrollments", ascending=True)
    )
    title = f"Bottom {top_n} Courses by Enrollment" if ascending else f"Top {top_n} Courses by Enrollment"
    color = PALETTE["accent"] if ascending else PALETTE["primary"]
    fig = px.bar(
        subset,
        x="Enrollments",
        y="CourseDisplayName",
        orientation="h",
        text="Enrollments",
        hover_data=["CourseCategory", "CourseLevel", "CourseType", "SharePct"],
        color_discrete_sequence=[color],
        labels={"CourseDisplayName": "Course", "Enrollments": "Enrollments"},
    )
    fig.update_traces(textposition="outside")
    fig.update_xaxes(range=[0, subset["Enrollments"].max() * 1.15 if not subset.empty else 10])
    return _apply_clean_layout(fig, title, height=430)


def plot_supply_vs_demand(sd_df: pd.DataFrame, dimension: str) -> go.Figure:
    melted = sd_df.melt(
        id_vars=[dimension],
        value_vars=["SupplySharePct", "DemandSharePct"],
        var_name="Metric",
        value_name="SharePct",
    )
    melted["Metric"] = melted["Metric"].map(
        {"SupplySharePct": "Catalog Supply (%)", "DemandSharePct": "Enrollment Demand (%)"}
    )
    fig = px.bar(
        melted,
        x=dimension,
        y="SharePct",
        color="Metric",
        barmode="group",
        color_discrete_map={
            "Catalog Supply (%)": PALETTE["muted"],
            "Enrollment Demand (%)": PALETTE["primary"],
        },
        labels={"SharePct": "Share (%)"},
    )
    fig.update_xaxes(tickangle=-30)
    return _apply_clean_layout(fig, f"Catalog Supply vs. Enrollment Demand by {dimension}", height=430)


def plot_normalized_heatmap(
    ct_pct: pd.DataFrame, title: str, x_label: str, y_label: str, height: int = 430
) -> go.Figure:
    fig = px.imshow(
        ct_pct,
        text_auto=".1f",
        aspect="auto",
        color_continuous_scale="Blues",
        labels=dict(x=x_label, y=y_label, color="Row Share (%)"),
    )
    return _apply_clean_layout(fig, title, height=height)


def plot_lorenz_curve(lorenz_df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=lorenz_df["CumUsersPct"],
            y=lorenz_df["CumEnrollmentsPct"],
            mode="lines",
            name="Actual Enrollment Concentration",
            line=dict(color=PALETTE["primary"], width=3),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[0, 100],
            y=[0, 100],
            mode="lines",
            name="Uniform Equality Line",
            line=dict(color=PALETTE["muted"], width=2, dash="dash"),
        )
    )
    fig.update_xaxes(title_text="Cumulative % of Active Learners (Ranked Highest to Lowest)")
    fig.update_yaxes(title_text="Cumulative % of Enrollments")
    return _apply_clean_layout(fig, "Pareto Concentration Curve of Learner Enrollments")


def plot_courses_per_learner_dist(dist_df: pd.DataFrame) -> go.Figure:
    fig = px.bar(
        dist_df,
        x="CoursesEnrolled",
        y="Learners",
        text="Learners",
        color_discrete_sequence=[PALETTE["secondary"]],
        hover_data=["LearnerSharePct", "EnrollmentSharePct"],
        labels={"CoursesEnrolled": "Courses Enrolled per Learner", "Learners": "Number of Learners"},
    )
    fig.update_traces(textposition="outside")
    fig.update_xaxes(dtick=1)
    fig.update_yaxes(range=[0, dist_df["Learners"].max() * 1.15 if not dist_df.empty else 10])
    return _apply_clean_layout(fig, "Bimodal Distribution of Courses Enrolled per Learner")


def plot_cluster_profiles(cluster_summary: pd.DataFrame, group_col: str = "PersonaName") -> go.Figure:
    metrics = ["AvgEnrollments", "AvgDistinctCategories", "AvgFreeSharePct", "AvgBeginnerSharePct", "AvgAdvancedSharePct"]
    fig = px.bar(
        cluster_summary,
        x=group_col,
        y="AvgEnrollments",
        color=group_col,
        text="Learners",
        color_discrete_sequence=PALETTE["categorical"],
        hover_data=metrics,
    )
    fig.update_traces(texttemplate="n=%{text}", textposition="outside", showlegend=False)
    fig.update_xaxes(tickangle=-15)
    fig.update_yaxes(range=[0, cluster_summary["AvgEnrollments"].max() * 1.2 if not cluster_summary.empty else 10])
    return _apply_clean_layout(fig, "Learner Personas: Mean Enrollments & Segment Size", height=440)


def plot_cooccurrence_heatmap(cooc_df: pd.DataFrame) -> go.Figure:
    fig = px.imshow(
        cooc_df,
        text_auto=True,
        aspect="auto",
        color_continuous_scale="Teal",
        labels=dict(x="Course Category", y="Course Category", color="Shared Learners"),
    )
    return _apply_clean_layout(fig, "Cross-Category Co-Enrollment Matrix (Unique Learners)", height=540)
