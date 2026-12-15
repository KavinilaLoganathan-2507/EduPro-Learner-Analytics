# EduPro Deployment & Internship Submission Checklist

## 1. Streamlit Community Cloud Deployment Steps
1. Ensure all changes are committed and pushed to `main` on `https://github.com/KavinilaLoganathan-2507/EduPro-Learner-Analytics.git`.
2. Sign in to [share.streamlit.io](https://share.streamlit.io) with your GitHub account.
3. Click **Create app** → **Yup, I have an app**:
   - **Repository:** `KavinilaLoganathan-2507/EduPro-Learner-Analytics`
   - **Branch:** `main`
   - **Main file path:** `app.py`
4. Click **Deploy!** (Streamlit Cloud installs `requirements.txt` automatically).
5. Verify all 9 pages load cleanly and test sidebar filter + CSV/Markdown downloads on the live URL.

---

## 2. Five Required Submission Deliverables

| # | Deliverable | Status | Link / Location |
| :- | :--- | :--- | :--- |
| 1 | **GitHub Repository URL** | Ready | `https://github.com/KavinilaLoganathan-2507/EduPro-Learner-Analytics` |
| 2 | **Research Paper URL** | Drafted | Export [docs/research_paper.md](research_paper.md) to PDF/Google Doc and paste share URL |
| 3 | **Deployed Streamlit App URL** | Ready to deploy | Deploy `app.py` on Streamlit Community Cloud and paste live URL |
| 4 | **Project Explanation Video URL** | Guide ready | Record walkthrough (see outline below), upload to YouTube/Drive, paste URL |
| 5 | **Internship Experience & Feedback Video URL** | Pending recording | Record personal reflection on Unified Mentor internship and paste URL |

---

## 3. Recommended 5-Minute Project Explanation Video Outline
1. **0:00–0:45 — Problem & Scope:** Descriptive learner intelligence on EduPro (`3,000` learners, `60` courses, `60` teachers, `10,000` enrollments in 2025). Explain why supervised prediction/revenue optimization are intentionally out of scope.
2. **0:45–1:45 — Data Quality & Integration (`Page 8`):** Show `0` nulls/orphans, highlight catching the 4th `Teachers` sheet and disambiguating duplicate `CourseName`s (*Deep Learning*, *NLP*) via `CourseID`.
3. **1:45–3:00 — Key Findings (`Pages 1–4`):** Walk through `15–35` age cohorts, `50.67%` Female / `49.33%` Male parity, Data Science demand lead (`9.16%`), and Chi-square tests ($p > 0.63$).
4. **3:00–4:15 — Bimodal Behavior & Clustering (`Pages 5–7`):** Show the `1–4` vs. `9–16` course split (`454` Power Learners = `60.86%` of enrollments, `Gini = 0.5459`, K-Means `k=2` silhouette `0.4284`) and cross-category co-enrollment heatmap.
5. **4:15–5:00 — Recommendations & Export (`Page 9`):** Demonstrate live sidebar filtering, dynamic insight regeneration, and downloading the stakeholder brief.
