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
    "ValidatorType",
    "NoneValidator",
    "TypesValidator",
    "ValuesSetValidator",
    "NumericValidator",
    "StringLenValidator",
    "StringRegexValidator",
    "none_validator",
    "bool_validator",
    "int_validator",
    "float_validator",
    "decimal_validator",
    "str_validator",
    "date_validator",
    "time_validator",
    "datetime_validator",
    "tuple_validator",
    "list_validator",
    "set_validator",
    "dict_validator",
)

from .base import BaseValidator
from .common import (
    NoneValidator,
    NumericValidator,
    StringLenValidator,
    StringRegexValidator,
    TypesValidator,
    ValuesSetValidator,
)
from .interfaces import ValidatorInterface, ValidatorType
from .presets import (
    bool_validator,
    date_validator,
    datetime_validator,
    decimal_validator,
    dict_validator,
    float_validator,
    int_validator,
    list_validator,
    none_validator,
    set_validator,
    str_validator,
    time_validator,
    tuple_validator,
)

NAME = "validation"
TITLE = "Validation"
DESCRIPTION = "Provides data validation functionality"

VERSION = (
    0,
    2,
    0,
)
PY_VERSION = (
    3,
    13,
)

AUTHOR = "Aliaksandr Karotki"
AUTHOR_EMAIL = "abkorotky@gmail.com"
