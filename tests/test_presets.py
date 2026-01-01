import datetime
import typing as t
from decimal import Decimal
from unittest import TestCase

from validation import (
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

if t.TYPE_CHECKING:
    ...


class PresetsTestCase(TestCase):

    def test_null_validator(self):
        none_validator(None)

        invalid = 1
        with self.assertRaises(ValueError) as err_cm:
            none_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Value is not None"
        assert err.args[1] == invalid

        inverted_validator = ~none_validator

        inverted_validator(1)

        invalid = None
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Value is None"
        assert err.args[1] == invalid

    def test_bool_type_validator(self):
        bool_type_validator(True)
        bool_type_validator(False)

        invalid = "not_bool"
        with self.assertRaises(ValueError) as err_cm:
            bool_type_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is not one of bool"
        assert err.args[1] == invalid

        inverted_validator = ~bool_type_validator

        inverted_validator("not_bool")

        invalid = True
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is one of bool"
        assert err.args[1] == invalid

    def test_int_type_validator(self):
        int_type_validator(1)

        invalid = "not_int"
        with self.assertRaises(ValueError) as err_cm:
            int_type_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is not one of int"
        assert err.args[1] == invalid

        inverted_validator = ~int_type_validator

        inverted_validator("not_int")

        invalid = 1
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is one of int"
        assert err.args[1] == invalid

    def test_float_type_validator(self):
        float_type_validator(1.0)

        invalid = "not_float"
        with self.assertRaises(ValueError) as err_cm:
            float_type_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is not one of float"
        assert err.args[1] == invalid

        inverted_validator = ~float_type_validator

        inverted_validator("not_float")

        invalid = 1.0
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is one of float"
        assert err.args[1] == invalid

    def test_decimal_type_validator(self):
        decimal_type_validator(Decimal("1.0"))

        invalid = "not_decimal"
        with self.assertRaises(ValueError) as err_cm:
            decimal_type_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is not one of Decimal"
        assert err.args[1] == invalid

        inverted_validator = ~decimal_type_validator
        inverted_validator("not_decimal")

        invalid = Decimal("1.0")
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is one of Decimal"
        assert err.args[1] == invalid

    def test_str_type_validator(self):
        str_type_validator("str")

        invalid = 1
        with self.assertRaises(ValueError) as err_cm:
            str_type_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is not one of str"
        assert err.args[1] == invalid

        inverted_validator = ~str_type_validator
        inverted_validator(1)

        invalid = "str"
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is one of str"
        assert err.args[1] == invalid

    def test_date_type_validator(self):
        date_type_validator(datetime.date.today())

        invalid = "not_date"
        with self.assertRaises(ValueError) as err_cm:
            date_type_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is not one of date"
        assert err.args[1] == invalid

        inverted_validator = ~date_type_validator
        inverted_validator("not_date")

        invalid = datetime.date.today()
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is one of date"
        assert err.args[1] == invalid

    def test_time_type_validator(self):
        time_type_validator(datetime.time.min)

        invalid = "not_time"
        with self.assertRaises(ValueError) as err_cm:
            time_type_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is not one of time"
        assert err.args[1] == invalid

        inverted_validator = ~time_type_validator
        inverted_validator("not_time")

        invalid = datetime.time.min
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is one of time"
        assert err.args[1] == invalid

    def test_datetime_type_validator(self):
        datetime_type_validator(datetime.datetime.now())

        invalid = "not_datetime"
        with self.assertRaises(ValueError) as err_cm:
            datetime_type_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is not one of datetime"
        assert err.args[1] == invalid

        inverted_validator = ~datetime_type_validator
        inverted_validator("not_datetime")

        invalid = datetime.datetime.now()
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is one of datetime"
        assert err.args[1] == invalid

    def test_tuple_type_validator(self):
        tuple_type_validator(
            (
                True,
                1,
                "test",
            )
        )

        invalid = "not_tuple"
        with self.assertRaises(ValueError) as err_cm:
            tuple_type_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is not one of tuple"
        assert err.args[1] == invalid

        inverted_validator = ~tuple_type_validator
        inverted_validator([True, 1, "test"])

        invalid = (True, 1, "test")
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is one of tuple"
        assert err.args[1] == invalid

    def test_list_type_validator(self):
        list_type_validator(["test"])

        invalid = "not_list"
        with self.assertRaises(ValueError) as err_cm:
            list_type_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is not one of list"
        assert err.args[1] == invalid

        inverted_validator = ~list_type_validator
        inverted_validator(("test",))

        invalid = ["test"]
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is one of list"
        assert err.args[1] == invalid

    def test_set_type_validator(self):
        set_type_validator({"test"})

        invalid = "not_set"
        with self.assertRaises(ValueError) as err_cm:
            set_type_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is not one of set"
        assert err.args[1] == invalid

        inverted_validator = ~set_type_validator
        inverted_validator(("test",))

        invalid = {"test"}
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is one of set"
        assert err.args[1] == invalid

    def test_dict_type_validator(self):
        dict_type_validator({"test": 1})

        invalid = "not_dict"
        with self.assertRaises(ValueError) as err_cm:
            dict_type_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is not one of dict"
        assert err.args[1] == invalid

        inverted_validator = ~dict_type_validator
        inverted_validator([("test", 1)])

        invalid = {"test": 1}
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is one of dict"
        assert err.args[1] == invalid
