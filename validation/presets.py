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

bool_type_validator = TypesValidator(bool)

int_type_validator = TypesValidator(int)

float_type_validator = TypesValidator(float)

decimal_type_validator = TypesValidator(Decimal)

str_type_validator = TypesValidator(str)

date_type_validator = TypesValidator(datetime.date)

time_type_validator = TypesValidator(datetime.time)

datetime_type_validator = TypesValidator(datetime.datetime)

tuple_type_validator = TypesValidator(tuple)

list_type_validator = TypesValidator(list)

set_type_validator = TypesValidator(set)

dict_type_validator = TypesValidator(dict)

opt_bool_type_validator = bool_type_validator | none_validator

opt_int_type_validator = int_type_validator | none_validator

opt_float_type_validator = float_type_validator | none_validator

opt_decimal_type_validator = decimal_type_validator | none_validator

opt_str_type_validator = str_type_validator | none_validator

opt_date_type_validator = date_type_validator | none_validator

opt_time_type_validator = time_type_validator | none_validator

opt_datetime_type_validator = datetime_type_validator | none_validator

opt_tuple_type_validator = tuple_type_validator | none_validator

opt_list_type_validator = list_type_validator | none_validator

opt_set_type_validator = set_type_validator | none_validator

opt_dict_type_validator = dict_type_validator | none_validator
