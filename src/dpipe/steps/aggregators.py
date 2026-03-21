"""Steps for aggregating data."""

from typing import Any

import pandas as pd

from dpipe.exceptions import StepError
from dpipe.steps.base import BaseStep


class GroupBy(BaseStep):
    """Group by columns and apply aggregation functions."""

    def __init__(self, params: dict[str, Any]) -> None:
        super().__init__(params)
        self._by: list[str] = params["by"] if isinstance(params["by"], list) else [params["by"]]
        self._agg: dict[str, str] = params["agg"]

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        missing = [c for c in self._by if c not in df.columns]
        if missing:
            raise StepError(self.name, f"Group columns not found: {missing}")
        missing_agg = [c for c in self._agg if c not in df.columns]
        if missing_agg:
            raise StepError(self.name, f"Aggregation columns not found: {missing_agg}")
        try:
            return df.groupby(self._by, as_index=False).agg(self._agg)
        except Exception as e:
            raise StepError(self.name, f"Aggregation failed: {e}") from e


class Summary(BaseStep):
    """Output descriptive statistics of numeric columns."""

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        numeric = df.select_dtypes(include="number")
        if numeric.empty:
            raise StepError(self.name, "No numeric columns found")
        desc = numeric.describe().T
        desc.index.name = "column"
        return desc.reset_index()
