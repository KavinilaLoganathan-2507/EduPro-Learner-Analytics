"""Learner segmentation: behavioral cohorts and validated unsupervised clustering."""

from typing import Any, Dict, List
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler


CLUSTER_FEATURES: List[str] = [
    "Age",
    "TotalEnrollments",
    "DistinctCategories",
    "FreeShare",
    "BeginnerShare",
    "AdvancedShare",
    "ActiveSpanDays",
]


def evaluate_kmeans_candidates(
    learner_profiles: pd.DataFrame, k_range: range = range(2, 7)
) -> Dict[str, Any]:
    """Evaluate K-Means clustering across k values using silhouette and inertia diagnostics."""
    if len(learner_profiles) < max(k_range) + 1:
        return {"feasible": False, "reason": "Insufficient learners for clustering."}

    feature_df = learner_profiles[CLUSTER_FEATURES].fillna(0.0).copy()
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(feature_df)

    results: List[Dict[str, Any]] = []
    best_k = None
    best_sil = -1.0
    best_labels = None

    for k in k_range:
        model = KMeans(n_clusters=k, n_init=20, random_state=42)
        labels = model.fit_predict(X_scaled)
        sil = float(silhouette_score(X_scaled, labels))
        results.append(
            {
                "k": k,
                "silhouette": round(sil, 4),
                "inertia": round(float(model.inertia_), 2),
            }
        )
        if sil > best_sil:
            best_sil = sil
            best_k = k
            best_labels = labels

    return {
        "feasible": best_sil >= 0.25,
        "best_k": best_k,
        "best_silhouette": round(best_sil, 4),
        "diagnostics": pd.DataFrame(results),
        "labels": best_labels,
        "features_used": CLUSTER_FEATURES,
    }


def assign_learner_personas(learner_profiles: pd.DataFrame) -> Dict[str, Any]:
    """Assign validated K-Means personas and compute readable cluster summaries."""
    eval_res = evaluate_kmeans_candidates(learner_profiles)
    out = learner_profiles.copy()

    if not eval_res.get("feasible") or eval_res.get("labels") is None:
        out["ClusterID"] = -1
        out["PersonaName"] = out["ActivityTier"]
        return {
            "clustered_profiles": out,
            "diagnostics": eval_res.get("diagnostics", pd.DataFrame()),
            "best_k": None,
            "best_silhouette": eval_res.get("best_silhouette", 0.0),
            "used_kmeans": False,
            "cluster_summary": _summarize_personas(out, "PersonaName"),
        }

    out["ClusterID"] = eval_res["labels"]
    summary_raw = _summarize_personas(out, "ClusterID")

    # Assign descriptive, evidence-grounded persona names based on cluster centroids
    names_map: Dict[int, str] = {}
    for _, row in summary_raw.iterrows():
        cid = int(row["ClusterID"])
        avg_enr = row["AvgEnrollments"]
        free_pct = row["AvgFreeSharePct"]
        beg_pct = row["AvgBeginnerSharePct"]
        adv_pct = row["AvgAdvancedSharePct"]
        avg_age = row["AvgAge"]

        if avg_enr >= 9:
            intensity = "Power Multi-Course Learners"
        elif avg_enr >= 2.5:
            intensity = "Moderate Explorers"
        else:
            intensity = "Focused / Single-Course"

        if free_pct >= 75:
            cost_pref = "Free-First"
        elif free_pct <= 35:
            cost_pref = "Paid-Oriented"
        else:
            cost_pref = "Mixed-Type"

        if adv_pct >= 45:
            lvl_pref = "Advanced-Skewed"
        elif beg_pct >= 45:
            lvl_pref = "Beginner-Focused"
        else:
            lvl_pref = "Balanced-Level"

        names_map[cid] = f"Cluster {cid}: {intensity} ({cost_pref}, {lvl_pref}, ~{avg_age:.0f}y)"

    out["PersonaName"] = out["ClusterID"].map(names_map)
    return {
        "clustered_profiles": out,
        "diagnostics": eval_res["diagnostics"],
        "best_k": eval_res["best_k"],
        "best_silhouette": eval_res["best_silhouette"],
        "used_kmeans": True,
        "cluster_summary": _summarize_personas(out, "PersonaName"),
    }


def _summarize_personas(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    summary = (
        df.groupby(group_col, as_index=False)
        .agg(
            Learners=("UserID", "count"),
            AvgAge=("Age", "mean"),
            FemalePct=("Gender", lambda s: (s == "Female").mean() * 100),
            AvgEnrollments=("TotalEnrollments", "mean"),
            AvgDistinctCategories=("DistinctCategories", "mean"),
            AvgFreeSharePct=("FreeShare", lambda s: s.mean() * 100),
            AvgBeginnerSharePct=("BeginnerShare", lambda s: s.mean() * 100),
            AvgIntermediateSharePct=("IntermediateShare", lambda s: s.mean() * 100),
            AvgAdvancedSharePct=("AdvancedShare", lambda s: s.mean() * 100),
            AvgActiveSpanDays=("ActiveSpanDays", "mean"),
        )
        .sort_values("AvgEnrollments", ascending=False)
        .reset_index(drop=True)
    )
    summary["LearnerSharePct"] = (summary["Learners"] / summary["Learners"].sum() * 100).round(2)
    numeric_cols = [c for c in summary.columns if c not in (group_col, "Learners")]
    summary[numeric_cols] = summary[numeric_cols].round(2)
    return summary
