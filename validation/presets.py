__all__ = (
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

import datetime
import typing as t
from decimal import Decimal

from .common import NoneValidator, TypesValidator

if t.TYPE_CHECKING:
    ...

none_validator = NoneValidator()
none_validator.set_final()

bool_validator = TypesValidator[bool](bool)

int_validator = TypesValidator[int](int)
float_validator = TypesValidator[float](float)
decimal_validator = TypesValidator[Decimal](Decimal)
str_validator = TypesValidator[str](str)

tuple_validator = TypesValidator[tuple](tuple)
list_validator = TypesValidator[list](list)
set_validator = TypesValidator[set](set)
dict_validator = TypesValidator[dict](dict)

date_validator = TypesValidator[datetime.date](datetime.date)
time_validator = TypesValidator[datetime.time](datetime.time)
datetime_validator = TypesValidator[datetime.datetime](datetime.datetime)
