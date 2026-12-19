import typing as t
from unittest import TestCase

from validation import NumericValidator

if t.TYPE_CHECKING:
    ...


class NumericValidatorTestCase(TestCase):
    def test_basic_flow_closed_open_range(self):
        v = NumericValidator[float](min=1.0, is_min_included=True, max=10.0)
        v(1.0)
        v(9.99)

        with self.assertRaises(ValueError) as err_cm:
            v(10.0)
        self.assertIs(type(err_cm.exception), ValueError)
        self.assertEqual(
            err_cm.exception.args, ("RANGE", v, 10.0, 1.0, True, 10.0, False)
        )

        iv = ~v
        iv(0)
        iv(10.0)

        with self.assertRaises(ValueError) as err_cm:
            iv(5.0)
        self.assertEqual(err_cm.exception.args, ("INVERTED", iv, 5.0))

    def test_basic_flow_open_closed_flow(self):
        v = NumericValidator[float](min=1.0, max=10.0, is_max_included=True)
        v(1.11)
        v(10.0)

        with self.assertRaises(ValueError) as err_cm:
            v(1.0)
        self.assertEqual(
            err_cm.exception.args, ("RANGE", v, 1.0, 1.0, False, 10.0, True)
        )

        with self.assertRaises(ValueError) as err_cm:
            v(12.0)
        self.assertEqual(
            err_cm.exception.args, ("RANGE", v, 12.0, 1.0, False, 10.0, True)
        )

    def test_not_defined_min_value_flow(self):
        v = NumericValidator[float](max=10.0)
        with self.assertRaises(ValueError) as err_cm:
            v(10.0)
        self.assertEqual(
            err_cm.exception.args, ("RANGE", v, 10.0, None, False, 10.0, False)
        )

    def test_not_defined_max_value_flow(self):
        v = NumericValidator[float](min=10.0)
        with self.assertRaises(ValueError) as err_cm:
            v(10.0)
        self.assertEqual(
            err_cm.exception.args, ("RANGE", v, 10.0, 10.0, False, None, False)
        )

    def test_code_and_rule(self):
        self.assertEqual(NumericValidator.ERR_CODE, "RANGE")
        self.assertEqual(NumericValidator(max=1).name, "range")
