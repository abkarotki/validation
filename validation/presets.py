__all__ = (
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

import datetime
import typing as t
from decimal import Decimal

from .common import NoneValidator, TypesValidator

if t.TYPE_CHECKING:
    ...

none_validator = NoneValidator()
none_validator.set_final()

bool_type_validator = TypesValidator[bool](bool)

int_type_validator = TypesValidator[int](int)
float_type_validator = TypesValidator[float](float)
decimal_type_validator = TypesValidator[Decimal](Decimal)
str_type_validator = TypesValidator[str](str)

tuple_type_validator = TypesValidator[tuple](tuple)
list_type_validator = TypesValidator[list](list)
set_type_validator = TypesValidator[set](set)
dict_type_validator = TypesValidator[dict](dict)

date_type_validator = TypesValidator[datetime.date](datetime.date)
time_type_validator = TypesValidator[datetime.time](datetime.time)
datetime_type_validator = TypesValidator[datetime.datetime](datetime.datetime)
