"""Validation.

Provides data validation functionality.
"""

__all__ = (
    "NAME",
    "VERSION",
    "PY_VERSION",
    "AUTHOR",
    "AUTHOR_EMAIL",
    "ValidatorInterface",
    "BaseValidator",
    "BaseValueValidator",
    "ValidatorType",
    "NoneValidator",
    "TypesValidator",
    "ValuesSetValidator",
    "SizeValidator",
    "SizeRangeValidator",
    "NumericValidator",
    "StringRegexValidator",
    "TupleValidator",
    "ListValidator",
    "SetValidator",
    "MapValidator",
    "DictValidator",
)

from .base import BaseValidator, BaseValueValidator
from .common import (
    NoneValidator,
    SizeRangeValidator,
    SizeValidator,
    TypesValidator,
    ValuesSetValidator,
)
from .interfaces import ValidatorInterface, ValidatorType
from .numeric import NumericValidator
from .strings import StringRegexValidator
from .structural import (
    DictValidator,
    ListValidator,
    MapValidator,
    SetValidator,
    TupleValidator,
)

NAME = "validation"
TITLE = "Validation"
DESCRIPTION = "Provides data validation functionality"

VERSION = (
    0,
    3,
    0,
)
PY_VERSION = (
    3,
    13,
)

AUTHOR = "Aliaksandr Karotki"
AUTHOR_EMAIL = "abkorotky@gmail.com"
