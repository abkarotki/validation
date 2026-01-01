import typing as t
from unittest import TestCase

from validation import (
    SizeRangeValidator,
    SizeValidator,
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
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is not one of float, int"
        assert err.args[1] == "1"

        iv = ~v
        iv("1")

        with self.assertRaises(ValueError) as err_cm:
            iv(1)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Type of value is one of float, int"
        assert err.args[1] == 1


class ValuesSetValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = ValuesSetValidator("a", "b")
        v("a")
        v("b")

        with self.assertRaises(ValueError) as err_cm:
            v("wrong")
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Value is not in ('a', 'b')"
        assert err.args[1] == "wrong"

        iv = ~v
        iv("wrong")

        with self.assertRaises(ValueError) as err_cm:
            iv("a")
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Value is in ('a', 'b')"
        assert err.args[1] == "a"


class SizeValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = SizeValidator[str](5)
        v("valid")

        with self.assertRaises(ValueError) as err_cm:
            v("invalid")
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Size of value is not 5"
        assert err.args[1] == "invalid"

        iv = ~v
        iv("invalid")

        with self.assertRaises(ValueError) as err_cm:
            iv("valid")
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Size of value is 5"
        assert err.args[1] == "valid"


class SizeRangeValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = SizeRangeValidator[str](min_size=5, max_size=12)
        v("valid value")

        with self.assertRaises(ValueError) as err_cm:
            v("invalid value")
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Size of value is not in [5, 12]"
        assert err.args[1] == "invalid value"

        iv = ~v
        iv("invalid value")

        with self.assertRaises(ValueError) as err_cm:
            iv("valid value")
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Size of value is in [5, 12]"
        assert err.args[1] == "valid value"
