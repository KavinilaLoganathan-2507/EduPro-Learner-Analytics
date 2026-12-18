# EduPro Learner Demographics & Course Enrollment Behavior Analytics

https://edupro-learner-analytics-ppyn8ywqg4evfwhzqqlmrf.streamlit.app/Data_Quality_Report

A modular descriptive analytics and interactive Streamlit intelligence platform examining **who EduPro learners are**, **how they choose courses**, and **how enrollment intensity varies across cohorts**. Built for the Unified Mentor Machine Learning Internship.

---

## Verified Dataset Snapshot (`data/raw/EduPro_dataset.xlsx`)
- **Users:** `3,000` learners (Ages `15–35`, median `25.0`; `50.67%` Female, `49.33%` Male)
- **Courses:** `60` courses across `12` categories (`38` Free, `22` Paid; `21` Beginner, `18` Intermediate, `21` Advanced)
- **Teachers:** `60` instructors across `12` expertise domains
- **Transactions:** `10,000` unique `(UserID, CourseID)` enrollments spanning `2025-01-01` to `2025-12-30`
- **Data Quality:** `0` missing values, `0` duplicate primary keys, `0` orphan foreign keys, and `2` disambiguated duplicate `CourseName`s (*Deep Learning*, *Natural Language Processing*) handled strictly by `CourseID`.

---

## Key Verified Findings
1. **Demographic Parity Across Categories & Levels:** Pearson's $\chi^2$ independence tests show no statistically significant divergence across `AgeGroup × CourseCategory` ($p = 0.9609$), `Gender × CourseCategory` ($p = 0.6427$), `AgeGroup × CourseLevel` ($p = 0.6320$), or `Gender × CourseLevel` ($p = 0.9058$).
2. **Bimodal Engagement Split:** **454 Power Learners (`15.13%`)** enrolling in `9–16` courses drive **`60.86%` (`6,086`)** of all enrollments, while **`1,620` learners (`54.00%`)** enroll in only a single course (`Gini = 0.5459`).
3. **Silhouette-Validated K-Means Personas:** Evaluating $k = 2..6$ peaks at **$k = 2$ (`silhouette = 0.4284`)**, cleanly separating Power Multi-Course Learners (mean `13.41` courses, `8.73` categories) from Focused/Single-Course Learners (mean `1.54` courses).
4. **Category & Type Demand:** **Data Science** (`916` enrollments, `9.16%`) leads demand; **Free** courses attract `64.03%` of enrollments.

---

## Application Modules (9-Page Streamlit Dashboard)
1. **Executive Overview** — Core KPIs, filter-synced insight engine, monthly trends, and category supply vs. demand
2. **Learner Demographics** — Age distribution, `15–35` cohorts, gender composition, and `Age × Gender` matrix
3. **Enrollment Analytics** — Temporal trends, demographic transaction shares, and `CourseID`-keyed top/bottom rankings
4. **Course Preference Analysis** — Supply vs. demand gaps, normalized heatmaps, and $\chi^2$ statistical tests
5. **Learner Segmentation** — K-Means diagnostics (silhouette/elbow), persona comparisons, and activity tiers
6. **Behavioral Insights** — Pareto/Lorenz concentration curve, bimodal course-count distribution, and category/level breadth
7. **Advanced Analytics** — Cross-category co-enrollment matrix, dynamic insights, and instructor alignment context
8. **Data Quality Report** — Non-destructive sheet, column, duplicate, and referential integrity audit
9. **Downloadable Reports** — CSV enrollment/KPI exports and dynamic Markdown stakeholder brief

---

## Project Structure
```text
EduPro/
├── app.py                        # Streamlit entry point (st.navigation)
├── pages/                        # 9 multipage dashboard views
├── src/                          # Data loading, validation, cleaning, integration, KPIs, EDA, clustering, charts
├── tests/                        # Pytest verification suite (10 unit & integration tests)
├── docs/                         # Data dictionary, research paper, executive summary, submission checklist
├── data/raw/                     # Original EduPro_dataset.xlsx (read-only)
├── pytest.ini
└── requirements.txt
```

---

## Quick Start (Local)

```powershell
# 1. Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run unit & integration tests
pytest -v

# 4. Launch Streamlit dashboard
streamlit run app.py
```

---

## Documentation & Deliverables
- [Data Dictionary](docs/data_dictionary.md)
- [Research Paper](docs/research_paper.md)
- [Government Stakeholder Executive Summary](docs/executive_summary.md)
- [Deployment & Internship Submission Checklist](docs/submission_checklist.md)
