import typing as t
from unittest import TestCase

from validation import (
    NoneValidator,
    SizeRangeValidator,
    SizeValidator,
    TypesValidator,
    ValuesSetValidator,
)

if t.TYPE_CHECKING:
    ...


class NoneValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = NoneValidator()
        v(None)

        with self.assertRaises(ValueError) as err_cm:
            v(0)
        self.assertIs(type(err_cm.exception), ValueError)
        self.assertEqual(err_cm.exception.args, ("NONE", v, 0))

        iv = ~v
        iv(0)

        with self.assertRaises(ValueError) as err_cm:
            iv(None)
        self.assertEqual(err_cm.exception.args, ("INVERTED", iv, None))

    def test_code_and_rule(self):
        self.assertEqual(NoneValidator.ERR_CODE, "NONE")
        self.assertEqual(NoneValidator().name, "none")


class TypesValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v: "TypesValidator" = TypesValidator(float, int)
        v(1)
        v(1.0)

        with self.assertRaises(ValueError) as err_cm:
            v("1")
        self.assertIs(type(err_cm.exception), ValueError)
        self.assertEqual(err_cm.exception.args, ("TYPE", v, "1", (float, int)))

        iv = ~v
        iv("1")

        with self.assertRaises(ValueError) as err_cm:
            iv(1)
        self.assertEqual(err_cm.exception.args, ("INVERTED", iv, 1))

    def test_code_and_rule(self):
        self.assertEqual(TypesValidator.ERR_CODE, "TYPE")
        self.assertEqual(TypesValidator(int).name, "type")


class ValuesSetValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = ValuesSetValidator("a", "b")
        v("a")
        v("b")

        with self.assertRaises(ValueError) as err_cm:
            v("wrong")
        self.assertIs(type(err_cm.exception), ValueError)
        self.assertEqual(
            err_cm.exception.args, ("VALUES", v, "wrong", ("a", "b"))
        )

        iv = ~v
        iv("wrong")

        with self.assertRaises(ValueError) as err_cm:
            iv("a")
        self.assertEqual(err_cm.exception.args, ("INVERTED", iv, "a"))

    def test_code_and_rule(self):
        self.assertEqual(ValuesSetValidator.ERR_CODE, "VALUES")
        self.assertEqual(ValuesSetValidator("a").name, "values")


class SizeValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = SizeValidator(size=5)
        v("12345")

        with self.assertRaises(ValueError) as err_cm:
            v("123456")
        self.assertIs(type(err_cm.exception), ValueError)
        self.assertEqual(err_cm.exception.args, ("SIZE", v, "123456", 5))

        iv = ~v
        iv("123456")

        with self.assertRaises(ValueError) as err_cm:
            iv("12345")
        self.assertEqual(err_cm.exception.args, ("INVERTED", iv, "12345"))

    def test_code_and_rule(self):
        self.assertEqual(SizeValidator.ERR_CODE, "SIZE")
        self.assertEqual(SizeValidator(1).name, "size")


class SizeRangeValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = SizeRangeValidator(min=5, max=10)
        v("1234567")

        with self.assertRaises(ValueError) as err_cm:
            v("123")
        self.assertIs(type(err_cm.exception), ValueError)
        self.assertEqual(err_cm.exception.args, ("SIZE_RANGE", v, "123", 5, 10))

        iv = ~v
        iv("1234567890ab")

        with self.assertRaises(ValueError) as err_cm:
            iv("1234567")
        self.assertEqual(err_cm.exception.args, ("INVERTED", iv, "1234567"))

    def test_too_long_value_fails_too(self):
        v = SizeRangeValidator(min=5, max=10)

        with self.assertRaises(ValueError) as err_cm:
            v("1234567890ab")
        self.assertEqual(
            err_cm.exception.args, ("SIZE_RANGE", v, "1234567890ab", 5, 10)
        )

    def test_code_and_rule(self):
        self.assertEqual(SizeRangeValidator.ERR_CODE, "SIZE_RANGE")
        self.assertEqual(SizeRangeValidator(1).name, "size_range")
