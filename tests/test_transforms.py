"""Tests for transform steps."""

import pandas as pd
import pytest

from dpipe.exceptions import StepError
from dpipe.steps.transforms import (
    AddColumn,
    CastTypes,
    DropNulls,
    FilterRows,
    RenameColumns,
    SelectColumns,
    Sort,
)


class TestSelectColumns:
    def test_selects_existing(self, sample_df: pd.DataFrame) -> None:
        step = SelectColumns({"columns": ["id", "name"]})
        result = step.run(sample_df)
        assert list(result.columns) == ["id", "name"]
        assert len(result) == 5

    def test_missing_column_raises(self, sample_df: pd.DataFrame) -> None:
        step = SelectColumns({"columns": ["id", "nonexistent"]})
        with pytest.raises(StepError, match="not found"):
            step.run(sample_df)


class TestFilterRows:
    def test_filters_by_condition(self, sample_df: pd.DataFrame) -> None:
        step = FilterRows({"condition": "amount > 2000"})
        result = step.run(sample_df)
        assert len(result) == 2
        assert set(result["name"]) == {"Bob", "Eve"}

    def test_invalid_condition_raises(self, sample_df: pd.DataFrame) -> None:
        step = FilterRows({"condition": "??invalid??"})
        with pytest.raises(StepError, match="Invalid filter"):
            step.run(sample_df)


class TestSort:
    def test_sort_ascending(self, sample_df: pd.DataFrame) -> None:
        step = Sort({"by": "quantity", "ascending": True})
        result = step.run(sample_df)
        assert result["quantity"].tolist() == [3, 5, 8, 10, 12]

    def test_sort_descending(self, sample_df: pd.DataFrame) -> None:
        step = Sort({"by": "quantity", "ascending": False})
        result = step.run(sample_df)
        assert result["quantity"].tolist() == [12, 10, 8, 5, 3]

    def test_missing_column_raises(self, sample_df: pd.DataFrame) -> None:
        step = Sort({"by": "nonexistent"})
        with pytest.raises(StepError, match="not found"):
            step.run(sample_df)


class TestRenameColumns:
    def test_renames(self, sample_df: pd.DataFrame) -> None:
        step = RenameColumns({"mapping": {"name": "full_name", "amount": "total"}})
        result = step.run(sample_df)
        assert "full_name" in result.columns
        assert "total" in result.columns
        assert "name" not in result.columns

    def test_missing_column_raises(self, sample_df: pd.DataFrame) -> None:
        step = RenameColumns({"mapping": {"nonexistent": "x"}})
        with pytest.raises(StepError, match="not found"):
            step.run(sample_df)


class TestAddColumn:
    def test_adds_computed_column(self, sample_df: pd.DataFrame) -> None:
        step = AddColumn({"name": "double_qty", "expression": "quantity * 2"})
        result = step.run(sample_df)
        assert "double_qty" in result.columns
        assert result["double_qty"].tolist() == [10, 20, 16, 6, 24]

    def test_invalid_expression_raises(self, sample_df: pd.DataFrame) -> None:
        step = AddColumn({"name": "bad", "expression": "nonexistent_col * 2"})
        with pytest.raises(StepError, match="Invalid expression"):
            step.run(sample_df)


class TestDropNulls:
    def test_drops_all_nulls(self, sample_df: pd.DataFrame) -> None:
        step = DropNulls({})
        result = step.run(sample_df)
        assert len(result) == 4  # row with None amount is dropped

    def test_drops_nulls_in_subset(self, sample_df: pd.DataFrame) -> None:
        step = DropNulls({"subset": ["amount"]})
        result = step.run(sample_df)
        assert len(result) == 4


class TestCastTypes:
    def test_casts_to_float(self) -> None:
        df = pd.DataFrame({"x": ["1", "2", "3"]})
        step = CastTypes({"columns": {"x": "float"}})
        result = step.run(df)
        assert result["x"].dtype == "float64"

    def test_missing_column_raises(self, sample_df: pd.DataFrame) -> None:
        step = CastTypes({"columns": {"nonexistent": "int"}})
        with pytest.raises(StepError, match="not found"):
            step.run(sample_df)
