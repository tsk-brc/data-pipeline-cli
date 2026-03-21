"""Pipeline configuration loader and validator."""

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, field_validator

from dpipe.exceptions import ConfigError


class StepConfig(BaseModel):
    """Configuration for a single pipeline step."""

    type: str
    params: dict[str, Any] = {}


class PipelineConfig(BaseModel):
    """Top-level pipeline configuration."""

    name: str
    description: str = ""
    steps: list[StepConfig]

    @field_validator("steps")
    @classmethod
    def steps_not_empty(cls, v: list[StepConfig]) -> list[StepConfig]:
        if not v:
            raise ValueError("Pipeline must have at least one step")
        return v


def load_config(path: Path) -> PipelineConfig:
    """Load and validate a pipeline configuration from a YAML file."""
    if not path.exists():
        raise ConfigError(f"Config file not found: {path}")
    if path.suffix not in (".yml", ".yaml"):
        raise ConfigError(f"Config file must be .yml or .yaml: {path}")

    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        raise ConfigError(f"Invalid YAML: {e}") from e

    if not isinstance(raw, dict):
        raise ConfigError("Config must be a YAML mapping")

    try:
        return PipelineConfig(**raw)
    except Exception as e:
        raise ConfigError(f"Invalid config: {e}") from e
