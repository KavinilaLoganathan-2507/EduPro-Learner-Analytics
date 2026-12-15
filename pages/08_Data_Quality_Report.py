"""Data Quality & Referential Integrity Report page."""

import streamlit as st

from src.ui_shared import get_pipeline_bundle

bundle = get_pipeline_bundle()
audit = bundle["audit"]
integ = audit["integrity_summary"]

st.title("Data Quality & Referential Integrity Report")
st.caption(
    "Automated non-destructive inspection of the original EduPro_dataset.xlsx workbook "
    "(Users, Teachers, Courses, Transactions)."
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Missing Cells", f"{int(audit['sheet_summary']['TotalMissing'].sum())}")
c2.metric("Orphan Foreign Keys", f"{integ['OrphanUserTransactions'] + integ['OrphanCourseTransactions'] + integ['OrphanTeacherTransactions']}")
c3.metric("Duplicate PKs / Rows", f"{int(audit['sheet_summary']['PKDuplicates'].sum())} / {int(audit['sheet_summary']['ExactRowDuplicates'].sum())}")
c4.metric("Transaction Date Span", f"{integ['DateMin']} → {integ['DateMax']}")

st.subheader("1. Sheet-Level Summary")
st.dataframe(audit["sheet_summary"], width="stretch", hide_index=True)

st.subheader("2. Cross-Sheet Integrity & Validation Checks")
checks_rows = [
    {"Check": "Learner Age Range (Min - Max)", "Observed Value": f"{int(integ['AgeMin'])} - {int(integ['AgeMax'])} yrs"},
    {"Check": "Learner Age IQR Outliers", "Observed Value": str(integ["AgeOutliersIQR"])},
    {"Check": "Invalid / Unparseable TransactionDates", "Observed Value": str(integ["InvalidDates"])},
    {"Check": "Duplicate (UserID, CourseID) Pairs", "Observed Value": str(integ["RepeatUserCourseEnrollments"])},
    {"Check": "Inactive Registered Users (0 Transactions)", "Observed Value": str(integ["InactiveUsersCount"])},
    {"Check": "Zero-Enrollment Courses", "Observed Value": str(integ["ZeroEnrollmentCoursesCount"])},
    {"Check": "Amount vs. CoursePrice Mismatches", "Observed Value": str(integ["PriceAmountMismatches"])},
    {"Check": "Duplicate CourseName Rows (Distinct CourseIDs)", "Observed Value": f"{integ['DuplicateCourseNameRows']} rows ({', '.join(integ['DuplicateCourseNames'])})"},
    {"Check": "Teacher Expertise == Course Category Match", "Observed Value": f"{integ['TeacherExpertiseMatchCount']:,} / 10,000 ({integ['TeacherExpertiseMatchPct']}%)"},
]
st.dataframe(checks_rows, width="stretch", hide_index=True)

if not audit["duplicate_course_names_df"].empty:
    st.subheader("3. Disambiguated Duplicate CourseNames (Keyed by CourseID)")
    st.info(
        "Two CourseName values appear under two distinct CourseIDs with different categories and levels. "
        "All dashboard analytics group strictly by CourseID."
    )
    st.dataframe(audit["duplicate_course_names_df"], width="stretch", hide_index=True)

st.subheader("4. Column-by-Column Schema & Null Audit")
st.dataframe(audit["column_details"], width="stretch", hide_index=True)
