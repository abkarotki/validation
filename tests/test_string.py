import typing as t
from unittest import TestCase

from validation import StringRegexValidator

if t.TYPE_CHECKING:
    ...


class StringRegexValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = StringRegexValidator(r"^[a-z]{5}$")
        v("valid")

        with self.assertRaises(ValueError) as err_cm:
            v("WRONG")
        err = err_cm.exception
        assert err.args[0] == "Value does not match with regex pattern"
        assert err.args[1] == v
        assert err.args[2] == "WRONG"
        assert err.args[3] == r"^[a-z]{5}$"

        iv = ~v
        iv("VALID")

        with self.assertRaises(ValueError) as err_cm:
            iv("wrong")
        err = err_cm.exception
        assert err.args[0] == "Inverted validator"
        assert err.args[1] == iv
        assert err.args[2] == "wrong"
