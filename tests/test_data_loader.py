"""Tests for raw dataset loading and schema validation."""

import pandas as pd
import pytest

from src.config import EXPECTED_SCHEMA
from src.data_loader import SchemaValidationError, load_raw_datasets


def test_load_raw_datasets_sheets_and_columns():
    datasets = load_raw_datasets()
    assert set(EXPECTED_SCHEMA.keys()).issubset(datasets.keys())
    for sheet, cols in EXPECTED_SCHEMA.items():
        df = datasets[sheet]
        assert not df.empty, f"{sheet} should not be empty"
        for col in cols:
            assert col in df.columns, f"{col} missing in {sheet}"


def test_load_raw_datasets_missing_file():
    with pytest.raises(FileNotFoundError):
        load_raw_datasets("non_existent_edupro.xlsx")


def test_schema_validation_error_on_bad_workbook(tmp_path):
    bad_path = tmp_path / "bad.xlsx"
    with pd.ExcelWriter(bad_path, engine="openpyxl") as writer:
        pd.DataFrame({"WrongCol": [1, 2]}).to_excel(writer, sheet_name="Users", index=False)
    with pytest.raises(SchemaValidationError):
        load_raw_datasets(bad_path)
