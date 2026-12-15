"""Central configuration, constants, schema expectations, and visual styling."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "EduPro_dataset.xlsx"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
DOCS_DIR = PROJECT_ROOT / "docs"

# Required columns per sheet based on verified EduPro_dataset.xlsx
EXPECTED_SCHEMA = {
    "Users": ["UserID", "UserName", "Age", "Gender", "Email"],
    "Teachers": [
        "TeacherID",
        "TeacherName",
        "Age",
        "Gender",
        "Expertise",
        "YearsOfExperience",
        "TeacherRating",
    ],
    "Courses": [
        "CourseID",
        "CourseName",
        "CourseCategory",
        "CourseType",
        "CourseLevel",
        "CoursePrice",
        "CourseDuration",
        "CourseRating",
    ],
    "Transactions": [
        "TransactionID",
        "UserID",
        "CourseID",
        "TransactionDate",
        "Amount",
        "PaymentMethod",
        "TeacherID",
    ],
}

# Age group segmentation tailored to verified Age range (15-35)
AGE_BINS = [14, 19, 24, 29, 35]
AGE_LABELS = ["15-19 (Pre-College)", "20-24 (Early Career)", "25-29 (Young Prof.)", "30-35 (Mid-Career)"]
AGE_SHORT_LABELS = ["15-19", "20-24", "25-29", "30-35"]

COURSE_LEVEL_ORDER = ["Beginner", "Intermediate", "Advanced"]
COURSE_TYPE_ORDER = ["Free", "Paid"]

# Consistent, accessible color palette (colorblind-friendly)
PALETTE = {
    "primary": "#1E3A8A",      # Deep Indigo
    "secondary": "#0D9488",    # Teal
    "accent": "#D97706",       # Amber
    "highlight": "#6366F1",    # Soft Violet
    "muted": "#64748B",        # Slate
    "bg_card": "#F8FAFC",
    "female": "#0D9488",
    "male": "#1E3A8A",
    "free": "#0D9488",
    "paid": "#D97706",
    "categorical": [
        "#1E3A8A",
        "#0D9488",
        "#D97706",
        "#6366F1",
        "#DC2626",
        "#059669",
        "#7C3AED",
        "#0284C7",
        "#CA8A04",
        "#BE185D",
        "#475569",
        "#0F766E",
    ],
}
