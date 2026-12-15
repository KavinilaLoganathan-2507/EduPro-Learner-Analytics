"""EduPro Learner Demographics and Course Enrollment Behavior Analytics — Streamlit App."""

import streamlit as st

from src.ui_shared import inject_custom_css

st.set_page_config(
    page_title="EduPro Learner Analytics",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_custom_css()

pages = [
    st.Page("pages/01_Executive_Overview.py", title="Executive Overview", icon="📊", default=True),
    st.Page("pages/02_Learner_Demographics.py", title="Learner Demographics", icon="👥"),
    st.Page("pages/03_Enrollment_Analytics.py", title="Enrollment Analytics", icon="📈"),
    st.Page("pages/04_Course_Preference.py", title="Course Preference Analysis", icon="📚"),
    st.Page("pages/05_Learner_Segmentation.py", title="Learner Segmentation", icon="🧩"),
    st.Page("pages/06_Behavioral_Insights.py", title="Behavioral Insights", icon="🔍"),
    st.Page("pages/07_Advanced_Analytics.py", title="Advanced Analytics", icon="🧠"),
    st.Page("pages/08_Data_Quality_Report.py", title="Data Quality Report", icon="🛡️"),
    st.Page("pages/09_Downloadable_Reports.py", title="Downloadable Reports", icon="📥"),
]

nav = st.navigation(pages)
nav.run()
