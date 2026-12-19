import typing as t
from unittest import TestCase

from validation import (
    NumericValidator,
    ValidationError,
)

if t.TYPE_CHECKING:
    ...


class NumericValidatorTestCase(TestCase):
    def test_basic_flow_closed_open_range(self):
        v = NumericValidator[float](min=1.0, is_min_included=True, max=10.0)
        v(1.0)
        v(9.99)

        with self.assertRaises(ValidationError) as err_cm:
            v(10.0)
        err = err_cm.exception
        self.assertEqual(err.violation.rule, "range")
        self.assertTrue(err.violation.message)
        self.assertEqual(err.violation.value_type, "float")
        self.assertEqual(err.violation.path, ())

        iv = ~v
        iv(0)
        iv(10.0)

        with self.assertRaises(ValidationError) as err_cm:
            iv(5.0)
        err = err_cm.exception
        self.assertEqual(err.violation.rule, "not_range")
        self.assertEqual(err.violation.message, "Inverted validator")
        self.assertEqual(err.violation.value_type, "float")

    def test_basic_flow_open_closed_flow(self):
        v = NumericValidator[float](min=1.0, max=10.0, is_max_included=True)
        v(1.11)
        v(10.0)

        with self.assertRaises(ValidationError) as err_cm:
            v(1.0)
        err = err_cm.exception
        self.assertEqual(err.violation.rule, "range")
        self.assertTrue(err.violation.message)
        self.assertEqual(err.violation.value_type, "float")

        with self.assertRaises(ValueError):
            v(12.0)

    def test_not_defined_min_value_flow(self):
        v = NumericValidator[float](max=10.0)
        with self.assertRaises(ValueError):
            v(10.0)

    def test_not_defined_max_value_flow(self):
        v = NumericValidator[float](min=10.0)
        with self.assertRaises(ValueError):
            v(10.0)
