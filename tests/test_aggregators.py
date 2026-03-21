"""Tests for aggregator steps."""

import pandas as pd
import pytest

from dpipe.exceptions import StepError
from dpipe.steps.aggregators import GroupBy, Summary


class TestGroupBy:
    def test_groups_and_sums(self, sample_df: pd.DataFrame) -> None:
        df = sample_df.dropna()  # remove null for clean aggregation
        step = GroupBy({"by": "region", "agg": {"quantity": "sum"}})
        result = step.run(df)
        # dropna removes the 福岡 row (amount=None), leaving 東京 and 大阪
        assert len(result) == 2
        assert "region" in result.columns
        assert "quantity" in result.columns

    def test_missing_group_column_raises(self, sample_df: pd.DataFrame) -> None:
        step = GroupBy({"by": "nonexistent", "agg": {"quantity": "sum"}})
        with pytest.raises(StepError, match="not found"):
            step.run(sample_df)

    def test_missing_agg_column_raises(self, sample_df: pd.DataFrame) -> None:
        step = GroupBy({"by": "region", "agg": {"nonexistent": "sum"}})
        with pytest.raises(StepError, match="not found"):
            step.run(sample_df)


class TestSummary:
    def test_produces_statistics(self, sample_df: pd.DataFrame) -> None:
        step = Summary({})
        result = step.run(sample_df)
        assert "column" in result.columns
        assert "mean" in result.columns
        assert len(result) >= 2  # at least id, amount, quantity

    def test_no_numeric_raises(self) -> None:
        df = pd.DataFrame({"name": ["a", "b"]})
        step = Summary({})
        with pytest.raises(StepError, match="No numeric"):
            step.run(df)
