# Learner Demographics and Course Enrollment Behavior Analysis on EduPro: A Descriptive Intelligence Study

## 1. Abstract
Understanding learner demographics and course enrollment behavior is essential for online education platforms seeking inclusive outreach, balanced catalog design, and sustained learner engagement. This study conducts a comprehensive descriptive analytics investigation of the EduPro platform across four relational tables: `Users` ($N = 3,000$), `Teachers` ($N = 60$), `Courses` ($N = 60$), and `Transactions` ($N = 10,000$) spanning January 1, 2025 through December 30, 2025. Using a non-destructive relational integration pipeline, exploratory data analysis (EDA), Chi-square ($\chi^2$) independence testing, Pareto concentration metrics, and silhouette-validated K-Means clustering, we examine how learner age (`15–35` years) and gender (`50.67%` Female, `49.33%` Male) relate to course categories, types (`Free` vs. `Paid`), and levels (`Beginner`, `Intermediate`, `Advanced`). Results reveal high demographic parity across course domains ($\chi^2$ tests show $p > 0.63$ and Cramér's $V < 0.03$ across age and gender cross-tabs), paired with strong behavioral concentration: a distinct bimodal split where **454 Power Learners (15.13%)** account for **60.86% (6,086)** of all enrollments (`Gini = 0.5459`), while **1,620 Single-Course Learners (54.00%)** enroll in only one course. We translate these verified findings into course planning, retention, and inclusivity recommendations and deploy an interactive 9-page Streamlit application for stakeholder exploration.

---

## 2. Introduction
Digital learning platforms serve heterogeneous cohorts ranging from pre-college students to mid-career professionals. While predictive modeling often dominates educational data mining, descriptive learner intelligence provides the foundational evidence required before building interventions: Who is actually enrolling? Which course topics and difficulty tiers attract different demographic segments? Are enrollments distributed evenly, or concentrated among a small subset of multi-course learners? This paper investigates these questions on **EduPro** using its verified 2025 operational workbook (`EduPro_dataset.xlsx`).

---

## 3. Problem Statement
EduPro possesses transactional enrollment logs alongside user demographic profiles, course metadata, and instructor records, but lacks an integrated analytical framework to turn these raw sheets into evidence-based decisions for curriculum planning, learner activation, targeted outreach, and demographic inclusivity. Specifically, decision-makers require clarity on:
1. Whether enrollment demand aligns with existing course supply across 12 subject categories, pricing tiers (`Free` vs. `Paid`), and difficulty levels.
2. Whether specific age cohorts or genders face under-representation or skew toward particular categories or levels.
3. How enrollment intensity varies across the learner base, and whether distinct behavioral personas exist.

---

## 4. Objectives
1. Perform a rigorous data quality and referential integrity audit across all four workbook sheets without modifying raw source files.
2. Design a reproducible relational integration pipeline linking `Users`, `Courses`, `Teachers`, and `Transactions`.
3. Conduct descriptive EDA across Learner Demographics, Enrollment Trends, Course Preferences, and Behavioral Insights.
4. Evaluate learner segmentation using unsupervised clustering validated by silhouette diagnostics.
5. Deliver a tested, multi-page interactive Streamlit analytics application, research report, and government stakeholder executive summary grounded strictly in verified metrics.

---

## 5. Dataset Description
The verified `EduPro_dataset.xlsx` workbook comprises four relational sheets:
- **`Users` (3,000 rows × 5 columns):** `UserID` (`PK`), `UserName`, `Age` (`15–35` years; mean `24.97`, median `25.0`, stdev `6.05`), `Gender` (`1,520` Female / `50.67%`; `1,480` Male / `49.33%`), and `Email` (excluded from modeling/UI).
- **`Courses` (60 rows × 8 columns):** `CourseID` (`PK`), `CourseName` (`58` unique names across `60` IDs), `CourseCategory` (`12` categories, `5` courses each), `CourseType` (`38` Free, `22` Paid), `CourseLevel` (`21` Beginner, `18` Intermediate, `21` Advanced), `CoursePrice` (`0` for Free; `0.78–490.90` for Paid), `CourseDuration` (`1.20–49.73` hrs), and `CourseRating` (`1.13–4.94`).
- **`Teachers` (60 rows × 7 columns):** `TeacherID` (`PK`), `TeacherName`, `Age` (`27–50`), `Gender` (`33` Male, `27` Female), `Expertise` (same `12` subject domains), `YearsOfExperience` (`1–24`), and `TeacherRating` (`1.05–4.97`).
- **`Transactions` (10,000 rows × 7 columns):** `TransactionID` (`PK`), `UserID` (`FK`), `CourseID` (`FK`), `TransactionDate` (`2025-01-01` to `2025-12-30`), `Amount`, `PaymentMethod` (`PayPal`: `3,389`, `Credit Card`: `3,333`, `Bank Transfer`: `3,278`), and `TeacherID` (`FK`).

---

## 6. Data Preprocessing & Quality Audit
Non-destructive automated auditing (`src/data_validator.py`) confirmed:
- **Completeness & Uniqueness:** `0` missing values, `0` whitespace/placeholder anomalies, `0` duplicate primary keys, and `0` exact duplicate rows across all four sheets.
- **Referential Integrity:** `0` orphan foreign keys in `Transactions` (`3,000/3,000` users active, `60/60` courses active, `60/60` teachers active). All `10,000` `(UserID, CourseID)` pairs are unique (`0` repeat same-course enrollments).
- **Critical Disambiguation (`CourseName` Collision):** Two titles—*Deep Learning* (`CR00028` Machine Learning/Paid/Advanced vs. `CR00049` Artificial Intelligence/Paid/Intermediate) and *Natural Language Processing* (`CR00029` Machine Learning/Free/Beginner vs. `CR00047` Artificial Intelligence/Paid/Intermediate)—share identical `CourseName` values. All analytics strictly key by `CourseID` and display `CourseName (CourseID)` where duplicated.
- **Tailored Age Segmentation:** Because `Users.Age` spans `15–35`, learners were segmented into four domain-appropriate cohorts: `15-19` (`731`, `24.37%`), `20-24` (`683`, `22.77%`), `25-29` (`728`, `24.27%`), and `30-35` (`858`, `28.60%`).

---

## 7. Exploratory Data Analysis & 8. Analytical Methodology
1. **Relational Integration:** `Transactions` ($N = 10,000$) was left-joined with `Users` (`UserID`), `Courses` (`CourseID`), and `Teachers` (`TeacherID`, prefixed to prevent column collisions), preserving `10,000` rows. A learner-level behavioral table ($N = 3,000$) was then aggregated per `UserID`.
2. **Cross-Tabulation & Independence Testing:** Contingency tables and row-normalized proportions were evaluated using Pearson's $\chi^2$ test of independence and Cramér's $V$ effect size across `AgeGroup × CourseCategory`, `Gender × CourseCategory`, `AgeGroup × CourseLevel`, and `Gender × CourseLevel`.
3. **Concentration & Diversity Metrics:** Enrollment inequality was quantified using top-decile/quintile shares, the Gini coefficient, and distinct categories per learner.
4. **Unsupervised Persona Discovery:** Standardized learner features (`Age`, `TotalEnrollments`, `DistinctCategories`, `FreeShare`, `BeginnerShare`, `AdvancedShare`, `ActiveSpanDays`) were clustered with K-Means across $k \in [2, 6]$, selecting $k$ via maximum silhouette score.

---

## 9. Results and Findings

### 9.1 Learner Demographics & Enrollment Volume
- **Learner Base:** `3,000` unique learners (`50.67%` Female, `49.33%` Male; median age `25.0`) generated `10,000` enrollments (`3.33` courses/learner on average).
- **Cohort Volume:** `30-35` is the largest cohort (`858` learners / `28.60%`, generating `2,885` enrollments), followed by `15-19` (`731` / `24.37%`, `2,435` enrollments), `25-29` (`728` / `24.27%`, `2,374` enrollments), and `20-24` (`683` / `22.77%`, `2,306` enrollments).
- **Temporal Stability:** Monthly enrollments ranged steadily between `762` (October 2025) and `899` (June 2025), averaging `833.3` transactions/month across all 12 months.

### 9.2 Course Preferences & Catalog Alignment
- **Top & Bottom Courses:** *Data Analysis with Python* (`CR00021`, `196` enrollments, `1.96%`), *Social Media Strategy* (`CR00058`, `194`, `1.94%`), and *Statistical Analysis* (`CR00025`, `192`, `1.92%`) lead demand; *AI for Beginners* (`CR00046`, `140`) and *SEO for E-commerce* (`CR00057`, `140`) rank lowest, showing tight spread across all `60` courses (`140–196`).
- **Category Supply vs. Demand:** With uniform catalog supply (`5` courses / `8.33%` per category), **Data Science** leads demand (`916` enrollments, `9.16%`, `+0.83%` over supply), followed by **Finance** (`864`, `8.64%`) and **Web Development** (`844`, `8.44%`), while **Programming** and **Marketing** tie at the lowest (`806` each, `8.06%`).
- **Course Type & Level:** **Free** courses (`63.33%` of catalog) attract `64.03%` (`6,403`) of enrollments vs. `35.97%` (`3,597`) for **Paid** courses. **Beginner** (`35.73%`), **Advanced** (`34.75%`), and **Intermediate** (`29.52%`) demand closely mirrors catalog supply (`35.0%`, `35.0%`, `30.0%`).

### 9.3 Demographic Independence Across Course Preferences
Chi-square tests reveal **no statistically significant demographic divergence** in category or level selection:
- `AgeGroup × CourseCategory`: $\chi^2 = 20.18$, $p = 0.9609$, Cramér's $V = 0.0259$
- `Gender × CourseCategory`: $\chi^2 = 8.77$, $p = 0.6427$, Cramér's $V = 0.0296$
- `AgeGroup × CourseLevel`: $\chi^2 = 4.33$, $p = 0.6320$, Cramér's $V = 0.0147$
- `Gender × CourseLevel`: $\chi^2 = 0.20$, $p = 0.9058$, Cramér's $V = 0.0044$

Both genders and all age cohorts (`15–35`) enroll across technical (`Data Science`, `AI`, `Cybersecurity`, `Programming`) and business/creative domains at nearly identical rates.

### 9.4 Bimodal Enrollment Behavior & Persona Discovery
- **Pareto Concentration:** Enrollment intensity exhibits strong inequality (`Gini = 0.5459`): the top `10%` of learners account for `42.34%` of enrollments and the top `20%` generate `66.52%`.
- **Bimodal Split (Zero Learners at 5–8 Courses):**
  - **Single-Course Learners (`1` course):** `1,620` learners (`54.00%`) → `1,620` enrollments (`16.20%`).
  - **Moderate Learners (`2–4` courses):** `926` learners (`30.87%`) → `2,294` enrollments (`22.94%`, mean `2.48` courses, `2.32` categories).
  - **Power Learners (`9–16` courses):** `454` learners (`15.13%`) → **`6,086` enrollments (`60.86%`)**, averaging `13.41` courses across `8.73` distinct categories over a `314.58`-day active span.
- **K-Means Validation:** Silhouette evaluation across $k = 2..6$ peaked cleanly at **$k = 2$ (`silhouette = 0.4284`)**, independently recovering the exact **Power Multi-Course Learners (`n = 454`)** vs. **Focused / Single-Course Learners (`n = 2,546`)** split, with virtually identical age (`24.95` vs. `24.98`) and gender balance (`50.66%` vs. `50.67%` Female).

### 9.5 Operational Context Note (`Teachers` Sheet)
Secondary inspection shows `Teachers.Expertise` matches `Courses.CourseCategory` in only `4,111 / 10,000` (`41.11%`) of transactions, highlighting an instructor-to-course assignment pattern worth reviewing operationally.

---

## 10. Visualizations
All figures are generated dynamically in the deployed Streamlit dashboard (`src/visualizations.py`), including: age histograms/box plots, monthly enrollment trend lines, supply-vs-demand grouped bars, normalized `AgeGroup × Category` and `Gender × Category` heatmaps, Lorenz concentration curve, bimodal courses-per-learner bar chart, K-Means silhouette/elbow diagnostics, and cross-category co-enrollment affinity matrix.

---

## 11. Recommendations
1. **Activate Single-Course Learners (`54.00%` of Users):** Because demographic profiles of Single-Course and Power Learners are identical (mean age `25.0`, ~`50%` Female), low multi-course conversion is driven by engagement/onboarding rather than demographics. Introduce guided cross-category learning pathways after a learner's first enrollment.
2. **Scale High-Demand Categories (`Data Science`, `Finance`):** Data Science achieves the highest demand per course (`183.2` enrollments/course vs. `161.2` in Programming/Marketing), indicating headroom for advanced follow-on specializations.
3. **Preserve & Benchmark Demographic Inclusivity:** Maintain EduPro's equitable outreach that currently yields near-50/50 gender participation across technical and non-technical domains, while investigating why learners aged `> 35` are absent from the platform.
4. **Disambiguate Catalog Metadata & Instructor Alignment:** Rename duplicate titles (*Deep Learning*, *Natural Language Processing*) to clarify level/track distinctions, and audit why `58.89%` of transactions link teachers outside their primary listed expertise.

---

## 12. Limitations
1. **No Completion or Outcome Fields:** The dataset records enrollment transactions only (`TransactionDate`, `CourseID`), so completion rates, dropout, assessment scores, and watch-time cannot be measured.
2. **Single-Year Horizon & Narrow Age Window:** Data spans only calendar year `2025` and ages `15–35`, limiting multi-year cohort tracking and older adult analysis.
3. **Uniform Synthetic-Like Distributions:** Near-zero Chi-square associations and uniform `5`-course category supply suggest clean benchmark/synthetic properties; findings should be re-validated against live production logs.

---

## 13. Conclusion
This study establishes an auditable, modular descriptive analytics pipeline for EduPro across `3,000` learners, `60` courses, `60` instructors, and `10,000` enrollments. While demographic participation (`Age 15–35`, `50.67%` Female) is remarkably balanced across all 12 categories and 3 difficulty levels, enrollment volume is heavily concentrated among `454` Power Learners (`60.86%` of volume). Addressing the `1,620` single-course drop-off gap represents EduPro's clearest lever for learner engagement growth.

---

## 14. References
1. EduPro Official Dataset (`EduPro_dataset.xlsx`) — Unified Mentor Internship Project Source.
2. McKinney, W. (2010). *Data Structures for Statistical Computing in Python* (Pandas). Proceedings of the 9th Python in Science Conference.
3. Pedregosa, F., et al. (2011). *Scikit-learn: Machine Learning in Python*. Journal of Machine Learning Research, 12, 2825–2830.
4. Virtanen, P., et al. (2020). *SciPy 1.0: Fundamental Algorithms for Scientific Computing in Python*. Nature Methods, 17, 261–272.
5. Plotly Technologies Inc. (2015). *Collaborative Data Science* (Plotly Python Graphing Library).
6. Streamlit Inc. *Streamlit Documentation for Interactive Data Applications*.
