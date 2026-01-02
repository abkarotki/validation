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
        err = err_cm.exception
        assert err.args[0] == "Value type is not one of enabled"
        assert err.args[1] == v
        assert err.args[2] == "1"
        assert err.args[3] == (float, int)

        iv = ~v
        iv("1")

        with self.assertRaises(ValueError) as err_cm:
            iv(1)
        err = err_cm.exception
        assert err.args[0] == "Inverted validator"
        assert err.args[1] == iv
        assert err.args[2] == 1


class ValuesSetValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = ValuesSetValidator("a", "b")
        v("a")
        v("b")

        with self.assertRaises(ValueError) as err_cm:
            v("wrong")
        err = err_cm.exception
        assert err.args[0] == "Value is not one of enabled"
        assert err.args[1] == v
        assert err.args[2] == "wrong"
        assert err.args[3] == ("a", "b")

        iv = ~v
        iv("wrong")

        with self.assertRaises(ValueError) as err_cm:
            iv("a")
        err = err_cm.exception
        assert err.args[0] == "Inverted validator"
        assert err.args[1] == iv
        assert err.args[2] == "a"


class SizeValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = SizeValidator(size=5)
        v("12345")

        with self.assertRaises(ValueError) as err_cm:
            v("123456")
        err = err_cm.exception
        assert err.args[0] == "Invalid value size"
        assert err.args[1] == v
        assert err.args[2] == "123456"
        assert err.args[3] == 5

        iv = ~v
        iv("123456")

        with self.assertRaises(ValueError) as err_cm:
            iv("12345")
        err = err_cm.exception
        assert err.args[0] == "Inverted validator"
        assert err.args[1] == iv
        assert err.args[2] == "12345"


class SizeRangeValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = SizeRangeValidator(min_size=5, max_size=10)
        v("1234567")

        with self.assertRaises(ValueError) as err_cm:
            v("123")
        err = err_cm.exception
        assert err.args[0] == "Value size is not in range"
        assert err.args[1] == v
        assert err.args[2] == "123"
        assert err.args[3] == 5
        assert err.args[4] == 10

        iv = ~v
        iv("1234567890ab")

        with self.assertRaises(ValueError) as err_cm:
            iv("1234567")
        err = err_cm.exception
        assert err.args[0] == "Inverted validator"
        assert err.args[1] == iv
        assert err.args[2] == "1234567"
