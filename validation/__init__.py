"""Validation.

Provides data validation functionality.
"""

__all__ = (
    "NAME",
    "VERSION",
    "PY_VERSION",
    "AUTHOR",
    "AUTHOR_EMAIL",
    "BaseValidator",
    "BaseValueValidator",
    "NoneValidator",
    "TypesValidator",
    "ValuesSetValidator",
    "SizeValidator",
    "SizeRangeValidator",
    "NumericValidator",
    "StringLenValidator",
    "StringRegexValidator",
    "TupleValidator",
    "TupleValueValidator",
    "none_validator",
    "bool_type_validator",
    "int_type_validator",
    "float_type_validator",
    "decimal_type_validator",
    "str_type_validator",
    "date_type_validator",
    "time_type_validator",
    "datetime_type_validator",
    "tuple_type_validator",
    "list_type_validator",
    "set_type_validator",
    "dict_type_validator",
)

from .base import BaseValidator, BaseValueValidator
from .common import (
    NoneValidator,
    SizeRangeValidator,
    SizeValidator,
    TypesValidator,
    ValuesSetValidator,
)
from .numeric import NumericValidator
from .presets import (
    bool_type_validator,
    date_type_validator,
    datetime_type_validator,
    decimal_type_validator,
    dict_type_validator,
    float_type_validator,
    int_type_validator,
    list_type_validator,
    none_validator,
    set_type_validator,
    str_type_validator,
    time_type_validator,
    tuple_type_validator,
)
from .strings import StringLenValidator, StringRegexValidator
from .structural import TupleValidator, TupleValueValidator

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
