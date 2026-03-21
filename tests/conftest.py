"""Shared test fixtures."""

from pathlib import Path

import pandas as pd
import pytest


@pytest.fixture
def sample_df() -> pd.DataFrame:
    """A small DataFrame for testing transforms and aggregators."""
    return pd.DataFrame(
        {
            "id": [1, 2, 3, 4, 5],
            "name": ["Alice", "Bob", "Charlie", "Diana", "Eve"],
            "region": ["東京", "大阪", "東京", "福岡", "大阪"],
            "amount": [1000, 2500, 1500, None, 3000],
            "quantity": [5, 10, 8, 3, 12],
        }
    )


@pytest.fixture
def sample_csv(tmp_path: Path) -> Path:
    """Write a sample CSV and return its path."""
    path = tmp_path / "test.csv"
    df = pd.DataFrame(
        {
            "id": [1, 2, 3],
            "name": ["A", "B", "C"],
            "value": [10, 20, 30],
        }
    )
    df.to_csv(path, index=False)
    return path


@pytest.fixture
def sample_json(tmp_path: Path) -> Path:
    """Write a sample JSON and return its path."""
    path = tmp_path / "test.json"
    df = pd.DataFrame(
        {
            "id": [1, 2],
            "label": ["x", "y"],
            "score": [0.5, 0.9],
        }
    )
    df.to_json(path, orient="records", indent=2)
    return path


@pytest.fixture
def sample_pipeline_yml(tmp_path: Path, sample_csv: Path) -> Path:
    """Write a sample pipeline YAML and return its path."""
    yml = tmp_path / "pipeline.yml"
    yml.write_text(
        f"""\
name: test-pipeline
description: "Integration test pipeline"
steps:
  - type: read_csv
    params:
      path: {sample_csv}
  - type: filter_rows
    params:
      condition: "value > 10"
  - type: sort
    params:
      by: value
      ascending: false
""",
        encoding="utf-8",
    )
    return yml
