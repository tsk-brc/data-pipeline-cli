"""Base class and registry for pipeline steps."""

from abc import ABC, abstractmethod
from typing import Any

import pandas as pd

STEP_REGISTRY: dict[str, type["BaseStep"]] = {}


class BaseStep(ABC):
    """Abstract base class for all pipeline steps.

    Subclasses are automatically registered in STEP_REGISTRY
    using their snake_case class name.
    """

    def __init__(self, params: dict[str, Any]) -> None:
        self.params = params

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        if not getattr(cls, "__abstractmethods__", None):
            name = _to_snake_case(cls.__name__)
            STEP_REGISTRY[name] = cls

    @property
    def name(self) -> str:
        return _to_snake_case(type(self).__name__)

    @abstractmethod
    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        """Execute this step on the given DataFrame."""


def _to_snake_case(name: str) -> str:
    """Convert CamelCase to snake_case."""
    result: list[str] = []
    for i, ch in enumerate(name):
        if ch.isupper() and i > 0:
            result.append("_")
        result.append(ch.lower())
    return "".join(result)
