"""Safe Excel/CSV data ingestion for EduPro datasets."""

from pathlib import Path
from typing import Dict, Union, IO
import pandas as pd

from src.config import EXPECTED_SCHEMA, RAW_DATA_PATH


class SchemaValidationError(ValueError):
    """Raised when required sheets or columns are missing from input data."""


def load_raw_datasets(
    source: Union[Path, str, IO[bytes]] = RAW_DATA_PATH,
    require_all_sheets: bool = True,
) -> Dict[str, pd.DataFrame]:
    """Load all sheets from the EduPro Excel workbook without modifying source data.

    Args:
        source: Path to the `.xlsx` workbook or binary file-like object.
        require_all_sheets: When True, verify all sheets in EXPECTED_SCHEMA exist.

    Returns:
        Dictionary mapping sheet names (`Users`, `Teachers`, `Courses`, `Transactions`)
        to raw DataFrames.
    """
    if isinstance(source, (str, Path)):
        path = Path(source)
        if not path.exists():
            raise FileNotFoundError(f"Dataset file not found at: {path}")

    excel_file = pd.ExcelFile(source, engine="openpyxl")
    available_sheets = set(excel_file.sheet_names)

    if require_all_sheets:
        missing_sheets = [s for s in EXPECTED_SCHEMA if s not in available_sheets]
        if missing_sheets:
            raise SchemaValidationError(
                f"Missing required sheets: {missing_sheets}. Found: {sorted(available_sheets)}"
            )

    datasets: Dict[str, pd.DataFrame] = {}
    for sheet_name in excel_file.sheet_names:
        df = pd.read_excel(excel_file, sheet_name=sheet_name)
        if sheet_name in EXPECTED_SCHEMA:
            expected_cols = EXPECTED_SCHEMA[sheet_name]
            missing_cols = [c for c in expected_cols if c not in df.columns]
            if missing_cols:
                raise SchemaValidationError(
                    f"Sheet '{sheet_name}' missing expected columns: {missing_cols}"
                )
        datasets[sheet_name] = df

    return datasets
