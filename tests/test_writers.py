"""Tests for writer steps."""

from pathlib import Path

import pandas as pd

from dpipe.steps.writers import WriteCsv, WriteJson


class TestWriteCsv:
    def test_writes_csv(self, tmp_path: Path, sample_df: pd.DataFrame) -> None:
        out = tmp_path / "out.csv"
        step = WriteCsv({"path": str(out)})
        result = step.run(sample_df)
        assert out.exists()
        loaded = pd.read_csv(out)
        assert len(loaded) == len(sample_df)
        # run() should return the same DataFrame
        assert len(result) == len(sample_df)

    def test_creates_parent_dirs(self, tmp_path: Path, sample_df: pd.DataFrame) -> None:
        out = tmp_path / "sub" / "dir" / "out.csv"
        step = WriteCsv({"path": str(out)})
        step.run(sample_df)
        assert out.exists()


class TestWriteJson:
    def test_writes_json(self, tmp_path: Path, sample_df: pd.DataFrame) -> None:
        out = tmp_path / "out.json"
        step = WriteJson({"path": str(out)})
        result = step.run(sample_df)
        assert out.exists()
        loaded = pd.read_json(out)
        assert len(loaded) == len(sample_df)
        assert len(result) == len(sample_df)
