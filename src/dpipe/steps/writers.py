"""Steps for writing output data."""

from pathlib import Path
from typing import Any

import pandas as pd

from dpipe.exceptions import WriterError
from dpipe.steps.base import BaseStep


class WriteCsv(BaseStep):
    """Write a DataFrame to a CSV file."""

    def __init__(self, params: dict[str, Any]) -> None:
        super().__init__(params)
        self._path = Path(params["path"])
        self._encoding = params.get("encoding", "utf-8")
        self._index = params.get("index", False)

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(self._path, encoding=self._encoding, index=self._index)
        except Exception as e:
            raise WriterError(f"Failed to write CSV: {e}") from e
        return df


class WriteJson(BaseStep):
    """Write a DataFrame to a JSON file."""

    def __init__(self, params: dict[str, Any]) -> None:
        super().__init__(params)
        self._path = Path(params["path"])
        self._orient = params.get("orient", "records")

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            df.to_json(self._path, orient=self._orient, force_ascii=False, indent=2)
        except Exception as e:
            raise WriterError(f"Failed to write JSON: {e}") from e
        return df
