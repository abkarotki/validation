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
    "ErrorVisitor",
    "BaseValidator",
    "BaseValueValidator",
    "AllOfValidator",
    "AnyOfValidator",
    "NotValidator",
    "explain_error",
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
    "OptionalKey",
)

from importlib.metadata import version as _dist_version

from .base import (
    AllOfValidator,
    AnyOfValidator,
    BaseValidator,
    BaseValueValidator,
    NotValidator,
    explain_error,
)
from .common import (
    NoneValidator,
    SizeRangeValidator,
    SizeValidator,
    TypesValidator,
    ValuesSetValidator,
)
from .errors import ErrorVisitor
from .interfaces import ValidatorInterface, ValidatorType
from .numeric import NumericValidator
from .strings import StringRegexValidator
from .structural import (
    DictValidator,
    ListValidator,
    MapValidator,
    OptionalKey,
    SetValidator,
    TupleValidator,
)

NAME = "validation"
TITLE = "Validation"
DESCRIPTION = "Provides data validation functionality"

VERSION = tuple(int(i) for i in _dist_version("ak-validation").split(".")[:3])
PY_VERSION = (
    3,
    13,
)

AUTHOR = "Aliaksandr Karotki"
AUTHOR_EMAIL = "abkarotki@gmail.com"
