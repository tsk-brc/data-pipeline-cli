"""Steps for transforming data."""

from typing import Any

import pandas as pd

from dpipe.exceptions import StepError
from dpipe.steps.base import BaseStep


class SelectColumns(BaseStep):
    """Select specific columns from the DataFrame."""

    def __init__(self, params: dict[str, Any]) -> None:
        super().__init__(params)
        self._columns: list[str] = params["columns"]

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        missing = [c for c in self._columns if c not in df.columns]
        if missing:
            raise StepError(self.name, f"Columns not found: {missing}")
        return df[self._columns].copy()


class FilterRows(BaseStep):
    """Filter rows using a pandas query expression."""

    def __init__(self, params: dict[str, Any]) -> None:
        super().__init__(params)
        self._condition: str = params["condition"]

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        try:
            return df.query(self._condition).copy()
        except Exception as e:
            raise StepError(self.name, f"Invalid filter condition: {e}") from e


class Sort(BaseStep):
    """Sort rows by one or more columns."""

    def __init__(self, params: dict[str, Any]) -> None:
        super().__init__(params)
        self._by: list[str] = params["by"] if isinstance(params["by"], list) else [params["by"]]
        self._ascending: bool = params.get("ascending", True)

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        missing = [c for c in self._by if c not in df.columns]
        if missing:
            raise StepError(self.name, f"Sort columns not found: {missing}")
        return df.sort_values(by=self._by, ascending=self._ascending).reset_index(drop=True)


class RenameColumns(BaseStep):
    """Rename columns using a mapping."""

    def __init__(self, params: dict[str, Any]) -> None:
        super().__init__(params)
        self._mapping: dict[str, str] = params["mapping"]

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        missing = [c for c in self._mapping if c not in df.columns]
        if missing:
            raise StepError(self.name, f"Columns to rename not found: {missing}")
        return df.rename(columns=self._mapping)


class AddColumn(BaseStep):
    """Add a new column using a pandas eval expression."""

    def __init__(self, params: dict[str, Any]) -> None:
        super().__init__(params)
        self._name: str = params["name"]
        self._expression: str = params["expression"]

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        try:
            result = df.copy()
            result[self._name] = result.eval(self._expression)
            return result
        except Exception as e:
            raise StepError(self.name, f"Invalid expression: {e}") from e


class DropNulls(BaseStep):
    """Drop rows with null values."""

    def __init__(self, params: dict[str, Any]) -> None:
        super().__init__(params)
        self._subset: list[str] | None = params.get("subset")

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        return df.dropna(subset=self._subset).reset_index(drop=True)


class CastTypes(BaseStep):
    """Cast column types."""

    TYPE_MAP = {
        "int": "int64",
        "float": "float64",
        "str": "str",
        "string": "str",
        "datetime": "datetime64[ns]",
        "bool": "bool",
    }

    def __init__(self, params: dict[str, Any]) -> None:
        super().__init__(params)
        self._columns: dict[str, str] = params["columns"]

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        result = df.copy()
        for col, dtype in self._columns.items():
            if col not in result.columns:
                raise StepError(self.name, f"Column not found: {col}")
            target = self.TYPE_MAP.get(dtype, dtype)
            try:
                result[col] = result[col].astype(target)
            except (ValueError, TypeError) as e:
                raise StepError(self.name, f"Cannot cast {col} to {dtype}: {e}") from e
        return result
