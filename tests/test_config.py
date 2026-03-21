"""Tests for configuration loading and validation."""

from pathlib import Path

import pytest

from dpipe.config import PipelineConfig, load_config
from dpipe.exceptions import ConfigError


class TestLoadConfig:
    def test_loads_valid_config(self, sample_pipeline_yml: Path) -> None:
        config = load_config(sample_pipeline_yml)
        assert config.name == "test-pipeline"
        assert len(config.steps) == 3

    def test_missing_file_raises(self, tmp_path: Path) -> None:
        with pytest.raises(ConfigError, match="not found"):
            load_config(tmp_path / "nonexistent.yml")

    def test_wrong_extension_raises(self, tmp_path: Path) -> None:
        path = tmp_path / "config.txt"
        path.write_text("name: test\nsteps: []")
        with pytest.raises(ConfigError, match="must be .yml"):
            load_config(path)

    def test_invalid_yaml_raises(self, tmp_path: Path) -> None:
        path = tmp_path / "bad.yml"
        path.write_text(": invalid: yaml: [")
        with pytest.raises(ConfigError):
            load_config(path)

    def test_empty_steps_raises(self, tmp_path: Path) -> None:
        path = tmp_path / "empty.yml"
        path.write_text("name: empty\nsteps: []")
        with pytest.raises(ConfigError, match="at least one step"):
            load_config(path)


class TestPipelineConfig:
    def test_valid_config(self) -> None:
        config = PipelineConfig(
            name="test",
            steps=[{"type": "read_csv", "params": {"path": "x.csv"}}],
        )
        assert config.name == "test"
        assert len(config.steps) == 1

    def test_missing_name_raises(self) -> None:
        with pytest.raises(ValueError):
            PipelineConfig(steps=[{"type": "read_csv", "params": {}}])
