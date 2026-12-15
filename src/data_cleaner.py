"""Non-destructive data standardization and feature enrichment for EduPro."""

from typing import Dict
import pandas as pd

from src.config import AGE_BINS, AGE_LABELS, AGE_SHORT_LABELS


def _strip_string_columns(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in out.columns:
        if out[col].dtype == object or pd.api.types.is_string_dtype(out[col]):
            out[col] = out[col].astype(str).str.strip().where(out[col].notna(), out[col])
    return out


def clean_users(users_df: pd.DataFrame) -> pd.DataFrame:
    """Standardize Users table and add tailored AgeGroup bands (15-35)."""
    df = _strip_string_columns(users_df)
    df["Age"] = pd.to_numeric(df["Age"], errors="coerce")
    df["AgeGroup"] = pd.cut(
        df["Age"],
        bins=AGE_BINS,
        labels=AGE_SHORT_LABELS,
        include_lowest=True,
    ).astype(str)
    df["AgeGroupLabel"] = pd.cut(
        df["Age"],
        bins=AGE_BINS,
        labels=AGE_LABELS,
        include_lowest=True,
    ).astype(str)
    return df


def clean_courses(courses_df: pd.DataFrame) -> pd.DataFrame:
    """Standardize Courses table and disambiguate duplicate CourseNames via CourseID."""
    df = _strip_string_columns(courses_df)
    dup_names = set(df.loc[df["CourseName"].duplicated(keep=False), "CourseName"])
    df["CourseDisplayName"] = df.apply(
        lambda row: f"{row['CourseName']} ({row['CourseID']})"
        if row["CourseName"] in dup_names
        else row["CourseName"],
        axis=1,
    )
    return df


def clean_teachers(teachers_df: pd.DataFrame) -> pd.DataFrame:
    """Standardize Teachers table without mutating raw inputs."""
    return _strip_string_columns(teachers_df)


def clean_transactions(tx_df: pd.DataFrame) -> pd.DataFrame:
    """Standardize Transactions table and derive temporal analysis fields."""
    df = _strip_string_columns(tx_df)
    df["TransactionDate"] = pd.to_datetime(df["TransactionDate"], errors="coerce")
    df["TransactionYear"] = df["TransactionDate"].dt.year
    df["TransactionMonth"] = df["TransactionDate"].dt.to_period("M").astype(str)
    df["TransactionMonthName"] = df["TransactionDate"].dt.strftime("%b %Y")
    df["TransactionQuarter"] = df["TransactionDate"].dt.to_period("Q").astype(str)
    df["TransactionDayOfWeek"] = df["TransactionDate"].dt.day_name()
    return df


def clean_all_datasets(datasets: Dict[str, pd.DataFrame]) -> Dict[str, pd.DataFrame]:
    """Return cleaned copies of all EduPro sheets."""
    return {
        "Users": clean_users(datasets["Users"]),
        "Courses": clean_courses(datasets["Courses"]),
        "Teachers": clean_teachers(datasets["Teachers"]),
        "Transactions": clean_transactions(datasets["Transactions"]),
    }
