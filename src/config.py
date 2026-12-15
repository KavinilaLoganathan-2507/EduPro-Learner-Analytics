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

# Consistent, executive light-theme color palette (colorblind-friendly)
PALETTE = {
    "primary": "#1E40AF",      # Executive Royal Indigo
    "secondary": "#0F766E",    # Deep Teal
    "accent": "#D97706",       # Warm Amber
    "highlight": "#4F46E5",    # Indigo Violet
    "muted": "#64748B",        # Cool Slate
    "text": "#0F172A",         # Deep Slate Ink
    "text_muted": "#475569",   # Muted Slate
    "border": "#E2E8F0",       # Subtle Hairline
    "bg_canvas": "#F8FAFC",    # Soft Alabaster
    "bg_card": "#FFFFFF",      # Pure White
    "female": "#0F766E",
    "male": "#1E40AF",
    "free": "#0F766E",
    "paid": "#D97706",
    "categorical": [
        "#1E40AF",
        "#0F766E",
        "#D97706",
        "#4F46E5",
        "#0284C7",
        "#059669",
        "#7C3AED",
        "#B45309",
        "#0D9488",
        "#3B82F6",
        "#475569",
        "#BE185D",
    ],
}
