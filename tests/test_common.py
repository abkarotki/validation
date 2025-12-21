import typing as t
from unittest import TestCase

from validation import (
    NumericValidator,
    StringLenValidator,
    StringRegexValidator,
    TypesValidator,
    ValuesSetValidator,
)

if t.TYPE_CHECKING:
    ...


class TypesValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v: "TypesValidator" = TypesValidator(float, int)
        v(1)
        v(1.0)

        with self.assertRaises(ValueError) as err_cm:
            v("1")
        err = err_cm.exception
        assert err.args[0] == "Type of the value is not one of float, int"
        assert err.args[1] == "1"

        iv = ~v
        iv("1")

        with self.assertRaises(ValueError) as err_cm:
            iv(1)
        err = err_cm.exception
        assert err.args[0] == "Type of the value is one of float, int"
        assert err.args[1] == 1


class ValuesSetValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = ValuesSetValidator("a", "b")
        v("a")
        v("b")

        with self.assertRaises(ValueError) as err_cm:
            v("wrong")
        err = err_cm.exception
        assert err.args[0] == "Value is not in ('a', 'b')"
        assert err.args[1] == "wrong"

        iv = ~v
        iv("wrong")

        with self.assertRaises(ValueError) as err_cm:
            iv("a")
        err = err_cm.exception
        assert err.args[0] == "Value is in ('a', 'b')"
        assert err.args[1] == "a"


class NumericValidatorTestCase(TestCase):
    def test_basic_flow_closed_open_range(self):
        v = NumericValidator(
            min_value=1.0, is_min_value_included=True, max_value=10.0
        )
        v(1.0)
        v(9.99)

        with self.assertRaises(ValueError) as err_cm:
            v(10.0)
        err = err_cm.exception
        assert err.args[0] == "Value is not in [1.0, 10.0)"
        assert err.args[1] == 10.0

        iv = ~v
        iv(0)
        iv(10.0)

        with self.assertRaises(ValueError) as err_cm:
            iv(5.0)
        err = err_cm.exception
        assert err.args[0] == "Value is in [1.0, 10.0)"
        assert err.args[1] == 5.0

    def test_basic_flow_open_closed_flow(self):
        v = NumericValidator(
            min_value=1.0, max_value=10.0, is_max_value_included=True
        )
        v(1.11)
        v(10.0)

        with self.assertRaises(ValueError) as err_cm:
            v(1.0)
        err = err_cm.exception
        assert err.args[0] == "Value is not in (1.0, 10.0]"
        assert err.args[1] == 1.0

        with self.assertRaises(ValueError) as err_cm:
            v(12.0)
        err = err_cm.exception
        assert err.args[0] == "Value is not in (1.0, 10.0]"
        assert err.args[1] == 12.0

    def test_not_defined_min_value_flow(self):
        v = NumericValidator(max_value=10.0)
        with self.assertRaises(ValueError):
            v(10.0)

    def test_not_defined_max_value_flow(self):
        v = NumericValidator(min_value=10.0)
        with self.assertRaises(ValueError):
            v(10.0)


class StringLenValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = StringLenValidator(min_len=8, max_len=15)
        v("valid_string")

        with self.assertRaises(ValueError) as err_cm:
            v("short")
        err = err_cm.exception
        assert err.args[0] == "String length is not in [8, 15]"
        assert err.args[1] == "short"

        with self.assertRaises(ValueError) as err_cm:
            v("very_long_string_that_is_too_long")
        err = err_cm.exception
        assert err.args[0] == "String length is not in [8, 15]"
        assert err.args[1] == "very_long_string_that_is_too_long"

        iv = ~v
        iv("short")
        iv("very_long_string_that_is_too_long")

        with self.assertRaises(ValueError) as err_cm:
            iv("wrong_string")
        err = err_cm.exception
        assert err.args[0] == "String length is in [8, 15]"
        assert err.args[1] == "wrong_string"


class StringRegexValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = StringRegexValidator(r"^[a-z]{5}$")
        v("valid")

        with self.assertRaises(ValueError) as err_cm:
            v("WRONG")
        err = err_cm.exception
        assert (
            err.args[0] == "Value does not match the regex pattern ^[a-z]{5}$"
        )
        assert err.args[1] == "WRONG"

        iv = ~v
        iv("VALID")

        with self.assertRaises(ValueError) as err_cm:
            iv("wrong")
        err = err_cm.exception
        assert err.args[0] == "Value matches the regex pattern ^[a-z]{5}$"
        assert err.args[1] == "wrong"
