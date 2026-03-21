"""Tests for reader steps."""

from pathlib import Path

import pandas as pd
import pytest

from dpipe.exceptions import ReaderError
from dpipe.steps.readers import ReadCsv, ReadJson


class TestReadCsv:
    def test_reads_csv(self, sample_csv: Path) -> None:
        step = ReadCsv({"path": str(sample_csv)})
        df = step.run(pd.DataFrame())
        assert len(df) == 3
        assert list(df.columns) == ["id", "name", "value"]

    def test_missing_file_raises(self, tmp_path: Path) -> None:
        step = ReadCsv({"path": str(tmp_path / "nonexistent.csv")})
        with pytest.raises(ReaderError, match="not found"):
            step.run(pd.DataFrame())

    def test_custom_separator(self, tmp_path: Path) -> None:
        path = tmp_path / "tab.csv"
        pd.DataFrame({"a": [1], "b": [2]}).to_csv(path, sep="\t", index=False)
        step = ReadCsv({"path": str(path), "separator": "\t"})
        df = step.run(pd.DataFrame())
        assert list(df.columns) == ["a", "b"]


class TestReadJson:
    def test_reads_json(self, sample_json: Path) -> None:
        step = ReadJson({"path": str(sample_json)})
        df = step.run(pd.DataFrame())
        assert len(df) == 2
        assert "score" in df.columns

    def test_missing_file_raises(self, tmp_path: Path) -> None:
        step = ReadJson({"path": str(tmp_path / "nonexistent.json")})
        with pytest.raises(ReaderError, match="not found"):
            step.run(pd.DataFrame())
