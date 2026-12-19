import typing as t
from unittest import TestCase

from validation import (
    SizeRangeValidator,
    SizeValidator,
    TypesValidator,
    ValidationError,
    ValuesSetValidator,
)

if t.TYPE_CHECKING:
    ...


class TypesValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v: "TypesValidator" = TypesValidator(float, int)
        v(1)
        v(1.0)

        with self.assertRaises(ValidationError) as err_cm:
            v("1")
        err = err_cm.exception
        self.assertEqual(err.violation.rule, "type")
        self.assertEqual(
            err.violation.message, "Value type is not one of enabled"
        )
        self.assertEqual(err.violation.value_type, "str")
        self.assertEqual(err.violation.path, ())

        iv = ~v
        iv("1")

        with self.assertRaises(ValidationError) as err_cm:
            iv(1)
        err = err_cm.exception
        self.assertEqual(err.violation.rule, "not_type")
        self.assertEqual(err.violation.message, "Inverted validator")
        self.assertEqual(err.violation.value_type, "int")


class ValuesSetValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = ValuesSetValidator("a", "b")
        v("a")
        v("b")

        with self.assertRaises(ValidationError) as err_cm:
            v("wrong")
        err = err_cm.exception
        self.assertEqual(err.violation.rule, "values")
        self.assertEqual(err.violation.message, "Value is not one of enabled")
        self.assertEqual(err.violation.value_type, "str")
        self.assertEqual(err.violation.path, ())

        iv = ~v
        iv("wrong")

        with self.assertRaises(ValidationError) as err_cm:
            iv("a")
        err = err_cm.exception
        self.assertEqual(err.violation.rule, "not_values")
        self.assertEqual(err.violation.message, "Inverted validator")
        self.assertEqual(err.violation.value_type, "str")


class SizeValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = SizeValidator(size=5)
        v("12345")

        with self.assertRaises(ValidationError) as err_cm:
            v("123456")
        err = err_cm.exception
        self.assertEqual(err.violation.rule, "size")
        self.assertTrue(err.violation.message)
        self.assertEqual(err.violation.value_type, "str")
        self.assertEqual(err.violation.path, ())

        iv = ~v
        iv("123456")

        with self.assertRaises(ValidationError) as err_cm:
            iv("12345")
        err = err_cm.exception
        self.assertEqual(err.violation.rule, "not_size")
        self.assertEqual(err.violation.message, "Inverted validator")
        self.assertEqual(err.violation.value_type, "str")


class SizeRangeValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = SizeRangeValidator(min=5, max=10)
        v("1234567")

        with self.assertRaises(ValidationError) as err_cm:
            v("123")
        err = err_cm.exception
        self.assertEqual(err.violation.rule, "size_range")
        self.assertTrue(err.violation.message)
        self.assertEqual(err.violation.value_type, "str")
        self.assertEqual(err.violation.path, ())

        iv = ~v
        iv("1234567890ab")

        with self.assertRaises(ValidationError) as err_cm:
            iv("1234567")
        err = err_cm.exception
        self.assertEqual(err.violation.rule, "not_size_range")
        self.assertEqual(err.violation.message, "Inverted validator")
        self.assertEqual(err.violation.value_type, "str")
