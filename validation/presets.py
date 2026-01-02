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
    "opt_bool_type_validator",
    "opt_int_type_validator",
    "opt_float_type_validator",
    "opt_decimal_type_validator",
    "opt_str_type_validator",
    "opt_date_type_validator",
    "opt_time_type_validator",
    "opt_datetime_type_validator",
    "opt_tuple_type_validator",
    "opt_list_type_validator",
    "opt_set_type_validator",
    "opt_dict_type_validator",
)

import datetime
import typing as t
from decimal import Decimal

from .common import NoneValidator, TypesValidator

if t.TYPE_CHECKING:
    ...

none_validator = NoneValidator()
none_validator.set_final()

bool_type_validator = TypesValidator(bool)
bool_type_validator.set_final()

int_type_validator = TypesValidator(int)
int_type_validator.set_final()

float_type_validator = TypesValidator(float)
float_type_validator.set_final()

decimal_type_validator = TypesValidator(Decimal)
decimal_type_validator.set_final()

str_type_validator = TypesValidator(str)
str_type_validator.set_final()

date_type_validator = TypesValidator(datetime.date)
date_type_validator.set_final()

time_type_validator = TypesValidator(datetime.time)
time_type_validator.set_final()

datetime_type_validator = TypesValidator(datetime.datetime)
datetime_type_validator.set_final()

tuple_type_validator = TypesValidator(tuple)
tuple_type_validator.set_final()

list_type_validator = TypesValidator(list)
list_type_validator.set_final()

set_type_validator = TypesValidator(set)
set_type_validator.set_final()

dict_type_validator = TypesValidator(dict)
dict_type_validator.set_final()

opt_bool_type_validator = bool_type_validator.clone() | none_validator.clone()
opt_bool_type_validator.set_final()

opt_int_type_validator = int_type_validator.clone() | none_validator.clone()
opt_int_type_validator.set_final()

opt_float_type_validator = float_type_validator.clone() | none_validator.clone()
opt_float_type_validator.set_final()

opt_decimal_type_validator = (
    decimal_type_validator.clone() | none_validator.clone()
)
opt_decimal_type_validator.set_final()

opt_str_type_validator = str_type_validator.clone() | none_validator.clone()
opt_str_type_validator.set_final()

opt_date_type_validator = date_type_validator.clone() | none_validator.clone()
opt_date_type_validator.set_final()

opt_time_type_validator = time_type_validator.clone() | none_validator.clone()
opt_time_type_validator.set_final()

opt_datetime_type_validator = (
    datetime_type_validator.clone() | none_validator.clone()
)
opt_datetime_type_validator.set_final()

opt_tuple_type_validator = tuple_type_validator.clone() | none_validator.clone()
opt_tuple_type_validator.set_final()

opt_list_type_validator = list_type_validator.clone() | none_validator.clone()
opt_list_type_validator.set_final()

opt_set_type_validator = set_type_validator.clone() | none_validator.clone()
opt_set_type_validator.set_final()

opt_dict_type_validator = dict_type_validator.clone() | none_validator.clone()
opt_dict_type_validator.set_final()
