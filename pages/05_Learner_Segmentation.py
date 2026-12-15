"""Learner Segmentation & Persona Discovery dashboard page."""

import plotly.express as px
import streamlit as st

from src.config import PALETTE
from src.ui_shared import get_pipeline_bundle, guard_empty_slice, render_sidebar_filters
from src.visualizations import plot_cluster_profiles

bundle = get_pipeline_bundle()
filtered, _ = render_sidebar_filters(bundle["master"])

st.title("Learner Segmentation & Persona Discovery")
st.caption(
    "Unsupervised K-Means clustering on learner behavioral & demographic features "
    "(validated via silhouette score across k=2..6), paired with Activity Tier cohorts."
)

if guard_empty_slice(filtered):
    st.stop()

persona_res = bundle["persona_res"]
profiles_all = bundle["profiles"]
active_user_ids = set(filtered["UserID"].unique())
profiles = profiles_all[profiles_all["UserID"].isin(active_user_ids)].copy()

c1, c2, c3 = st.columns(3)
c1.metric("Segmentation Method", "K-Means Clustering" if persona_res["used_kmeans"] else "Behavioral Tiers")
c2.metric("Optimal k", str(persona_res["best_k"]) if persona_res["best_k"] else "N/A")
c3.metric("Silhouette Score", f"{persona_res['best_silhouette']:.4f}")

if not persona_res["diagnostics"].empty:
    with st.expander("Clustering Model Selection Diagnostics (k = 2..6)", expanded=False):
        d_col1, d_col2 = st.columns(2)
        with d_col1:
            fig_sil = px.line(
                persona_res["diagnostics"],
                x="k",
                y="silhouette",
                markers=True,
                title="Silhouette Score by Number of Clusters (k)",
                color_discrete_sequence=[PALETTE["primary"]],
            )
            fig_sil.update_layout(plot_bgcolor="white", paper_bgcolor="white")
            st.plotly_chart(fig_sil, width="stretch")
        with d_col2:
            fig_elb = px.line(
                persona_res["diagnostics"],
                x="k",
                y="inertia",
                markers=True,
                title="Elbow Curve (Inertia by k)",
                color_discrete_sequence=[PALETTE["secondary"]],
            )
            fig_elb.update_layout(plot_bgcolor="white", paper_bgcolor="white")
            st.plotly_chart(fig_elb, width="stretch")

# Recompute summary on filtered active learners
from src.segmentation import _summarize_personas

filtered_summary = _summarize_personas(profiles, "PersonaName")
st.plotly_chart(plot_cluster_profiles(filtered_summary, "PersonaName"), width="stretch")

st.subheader("Persona Profile Comparison (Filtered Active Learners)")
st.dataframe(filtered_summary, width="stretch", hide_index=True)

st.subheader("Activity Tier Breakdown (Standard vs. Power Learners)")
tier_summary = _summarize_personas(profiles, "ActivityTier")
st.dataframe(tier_summary, width="stretch", hide_index=True)
