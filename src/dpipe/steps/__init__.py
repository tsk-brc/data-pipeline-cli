"""Pipeline step registry.

All step classes are auto-registered in STEP_REGISTRY on import.
"""

from dpipe.steps.aggregators import GroupBy, Summary
from dpipe.steps.base import STEP_REGISTRY, BaseStep
from dpipe.steps.readers import ReadCsv, ReadExcel, ReadJson
from dpipe.steps.transforms import (
    AddColumn,
    CastTypes,
    DropNulls,
    FilterRows,
    RenameColumns,
    SelectColumns,
    Sort,
)
from dpipe.steps.writers import WriteCsv, WriteJson

__all__ = [
    "STEP_REGISTRY",
    "BaseStep",
    "ReadCsv",
    "ReadJson",
    "ReadExcel",
    "SelectColumns",
    "FilterRows",
    "Sort",
    "RenameColumns",
    "AddColumn",
    "DropNulls",
    "CastTypes",
    "GroupBy",
    "Summary",
    "WriteCsv",
    "WriteJson",
]
