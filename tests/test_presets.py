import datetime
import typing as t
from decimal import Decimal
from unittest import TestCase

from validation import (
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

if t.TYPE_CHECKING:
    ...


class PresetsTestCase(TestCase):

    def test_null_validator(self):
        none_validator(None)

        invalid = 1
        with self.assertRaises(ValueError) as err_cm:
            none_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Value is not None"
        assert err.args[1] == invalid

        inverted_validator = ~none_validator

        inverted_validator(1)

        invalid = None
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Value is None"
        assert err.args[1] == invalid

    def test_bool_validator(self):
        bool_validator(True)
        bool_validator(False)

        invalid = "not_bool"
        with self.assertRaises(ValueError) as err_cm:
            bool_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is not one of bool"
        assert err.args[1] == invalid

        inverted_validator = ~bool_validator

        inverted_validator("not_bool")

        invalid = True
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is one of bool"
        assert err.args[1] == invalid

    def test_int_validator(self):
        int_validator(1)

        invalid = "not_int"
        with self.assertRaises(ValueError) as err_cm:
            int_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is not one of int"
        assert err.args[1] == invalid

        inverted_validator = ~int_validator

        inverted_validator("not_int")

        invalid = 1
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is one of int"
        assert err.args[1] == invalid

    def test_float_validator(self):
        float_validator(1.0)

        invalid = "not_float"
        with self.assertRaises(ValueError) as err_cm:
            float_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is not one of float"
        assert err.args[1] == invalid

        inverted_validator = ~float_validator

        inverted_validator("not_float")

        invalid = 1.0
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is one of float"
        assert err.args[1] == invalid

    def test_decimal_validator(self):
        decimal_validator(Decimal("1.0"))

        invalid = "not_decimal"
        with self.assertRaises(ValueError) as err_cm:
            decimal_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is not one of Decimal"
        assert err.args[1] == invalid

        inverted_validator = ~decimal_validator
        inverted_validator("not_decimal")

        invalid = Decimal("1.0")
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is one of Decimal"
        assert err.args[1] == invalid

    def test_str_validator(self):
        str_validator("str")

        invalid = 1
        with self.assertRaises(ValueError) as err_cm:
            str_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is not one of str"
        assert err.args[1] == invalid

        inverted_validator = ~str_validator
        inverted_validator(1)

        invalid = "str"
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is one of str"
        assert err.args[1] == invalid

    def test_date_validator(self):
        date_validator(datetime.date.today())

        invalid = "not_date"
        with self.assertRaises(ValueError) as err_cm:
            date_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is not one of date"
        assert err.args[1] == invalid

        inverted_validator = ~date_validator
        inverted_validator("not_date")

        invalid = datetime.date.today()
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is one of date"
        assert err.args[1] == invalid

    def test_time_validator(self):
        time_validator(datetime.time.min)

        invalid = "not_time"
        with self.assertRaises(ValueError) as err_cm:
            time_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is not one of time"
        assert err.args[1] == invalid

        inverted_validator = ~time_validator
        inverted_validator("not_time")

        invalid = datetime.time.min
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is one of time"
        assert err.args[1] == invalid

    def test_datetime_validator(self):
        datetime_validator(datetime.datetime.now())

        invalid = "not_datetime"
        with self.assertRaises(ValueError) as err_cm:
            datetime_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is not one of datetime"
        assert err.args[1] == invalid

        inverted_validator = ~datetime_validator
        inverted_validator("not_datetime")

        invalid = datetime.datetime.now()
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is one of datetime"
        assert err.args[1] == invalid

    def test_tuple_validator(self):
        tuple_validator(
            (
                True,
                1,
                "test",
            )
        )

        invalid = "not_tuple"
        with self.assertRaises(ValueError) as err_cm:
            tuple_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is not one of tuple"
        assert err.args[1] == invalid

        inverted_validator = ~tuple_validator
        inverted_validator([True, 1, "test"])

        invalid = (True, 1, "test")
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is one of tuple"
        assert err.args[1] == invalid

    def test_list_validator(self):
        list_validator(["test"])

        invalid = "not_list"
        with self.assertRaises(ValueError) as err_cm:
            list_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is not one of list"
        assert err.args[1] == invalid

        inverted_validator = ~list_validator
        inverted_validator(("test",))

        invalid = ["test"]
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is one of list"
        assert err.args[1] == invalid

    def test_set_validator(self):
        set_validator({"test"})

        invalid = "not_set"
        with self.assertRaises(ValueError) as err_cm:
            set_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is not one of set"
        assert err.args[1] == invalid

        inverted_validator = ~set_validator
        inverted_validator(("test",))

        invalid = {"test"}
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is one of set"
        assert err.args[1] == invalid

    def test_dict_validator(self):
        dict_validator({"test": 1})

        invalid = "not_dict"
        with self.assertRaises(ValueError) as err_cm:
            dict_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is not one of dict"
        assert err.args[1] == invalid

        inverted_validator = ~dict_validator
        inverted_validator([("test", 1)])

        invalid = {"test": 1}
        with self.assertRaises(ValueError) as err_cm:
            inverted_validator(invalid)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is one of dict"
        assert err.args[1] == invalid
