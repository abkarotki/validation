import typing as t
from unittest import TestCase

from validation import (
    NumericValidator,
)

if t.TYPE_CHECKING:
    ...


class NumericValidatorTestCase(TestCase):
    def test_basic_flow_closed_open_range(self):
        v = NumericValidator[float](
            min_value=1.0, is_min_value_included=True, max_value=10.0
        )
        v(1.0)
        v(9.99)

        with self.assertRaises(ValueError) as err_cm:
            v(10.0)
        err = err_cm.exception
        assert err.args[0] == "Value is not in range"
        assert err.args[1] == v
        assert err.args[2] == 10.0
        assert err.args[3] == 1.0
        assert err.args[4] is True
        assert err.args[5] == 10.0
        assert err.args[6] is False

        iv = ~v
        iv(0)
        iv(10.0)

        with self.assertRaises(ValueError) as err_cm:
            iv(5.0)
        err = err_cm.exception
        assert err.args[0] == "Inverted validator"
        assert err.args[1] == iv
        assert err.args[2] == 5.0

    def test_basic_flow_open_closed_flow(self):
        v = NumericValidator[float](
            min_value=1.0, max_value=10.0, is_max_value_included=True
        )
        v(1.11)
        v(10.0)

        with self.assertRaises(ValueError) as err_cm:
            v(1.0)
        err = err_cm.exception
        assert err.args[0] == "Value is not in range"
        assert err.args[1] == v
        assert err.args[2] == 1.0
        assert err.args[3] == 1.0
        assert err.args[4] is False
        assert err.args[5] == 10.0
        assert err.args[6] is True

        with self.assertRaises(ValueError):
            v(12.0)

    def test_not_defined_min_value_flow(self):
        v = NumericValidator[float](max_value=10.0)
        with self.assertRaises(ValueError):
            v(10.0)

    def test_not_defined_max_value_flow(self):
        v = NumericValidator[float](min_value=10.0)
        with self.assertRaises(ValueError):
            v(10.0)
