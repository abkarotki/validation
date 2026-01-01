import typing as t
from unittest import TestCase

from validation import NumericValidator

if t.TYPE_CHECKING:
    ...


class NumericValidatorTestCase(TestCase):
    def test_basic_flow_closed_open_range(self):
        v = NumericValidator(
            min_value=1.0, is_min_value_included=True, max_value=10.0
        )
        v(1.0)
        v(9.99)

        with self.assertRaises(ValueError) as err_cm:
            v(10.0)
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Value is not in [1.0, 10.0)"
        assert err.args[1] == 10.0

        iv = ~v
        iv(0)
        iv(10.0)

        with self.assertRaises(ValueError) as err_cm:
            iv(5.0)
        err_wr = err_cm.exception
        err = err_wr.args[0]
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
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Value is not in (1.0, 10.0]"
        assert err.args[1] == 1.0

        with self.assertRaises(ValueError) as err_cm:
            v(12.0)
        err_wr = err_cm.exception
        err = err_wr.args[0]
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
