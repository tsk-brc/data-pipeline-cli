"""Steps for reading input data."""

from pathlib import Path
from typing import Any

import pandas as pd

from dpipe.exceptions import ReaderError
from dpipe.steps.base import BaseStep


class ReadCsv(BaseStep):
    """Read a CSV file into a DataFrame."""

    def __init__(self, params: dict[str, Any]) -> None:
        super().__init__(params)
        self._path = Path(params["path"])
        self._encoding = params.get("encoding", "utf-8")
        self._separator = params.get("separator", ",")

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        if not self._path.exists():
            raise ReaderError(f"File not found: {self._path}")
        return pd.read_csv(self._path, encoding=self._encoding, sep=self._separator)


class ReadJson(BaseStep):
    """Read a JSON file into a DataFrame."""

    def __init__(self, params: dict[str, Any]) -> None:
        super().__init__(params)
        self._path = Path(params["path"])
        self._encoding = params.get("encoding", "utf-8")

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        if not self._path.exists():
            raise ReaderError(f"File not found: {self._path}")
        return pd.read_json(self._path, encoding=self._encoding)


class ReadExcel(BaseStep):
    """Read an Excel file into a DataFrame."""

    def __init__(self, params: dict[str, Any]) -> None:
        super().__init__(params)
        self._path = Path(params["path"])
        self._sheet = params.get("sheet", 0)

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        if not self._path.exists():
            raise ReaderError(f"File not found: {self._path}")
        return pd.read_excel(self._path, sheet_name=self._sheet)
