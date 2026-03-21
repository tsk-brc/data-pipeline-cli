"""Tests for pipeline execution."""

from pathlib import Path

import pytest

from dpipe.config import load_config
from dpipe.exceptions import DpipeError
from dpipe.pipeline import Pipeline


class TestPipeline:
    def test_runs_full_pipeline(self, sample_pipeline_yml: Path) -> None:
        config = load_config(sample_pipeline_yml)
        pipeline = Pipeline(config)
        result = pipeline.run()
        # filter_rows: value > 10 → rows with value 20, 30
        assert len(result) == 2
        # sort desc → 30, 20
        assert result["value"].tolist() == [30, 20]

    def test_dry_run_does_not_execute(self, sample_pipeline_yml: Path) -> None:
        config = load_config(sample_pipeline_yml)
        pipeline = Pipeline(config)
        result = pipeline.run(dry_run=True)
        assert len(result) == 0  # dry run returns empty df

    def test_unknown_step_type_raises(self, tmp_path: Path) -> None:
        yml = tmp_path / "bad_step.yml"
        yml.write_text(
            "name: test\nsteps:\n  - type: nonexistent_step\n    params: {}\n",
            encoding="utf-8",
        )
        config = load_config(yml)
        with pytest.raises(DpipeError, match="Unknown step type"):
            Pipeline(config)
