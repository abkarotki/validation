import typing as t
from unittest import TestCase

from validation import (
    StringLenValidator,
    StringRegexValidator,
)

if t.TYPE_CHECKING:
    ...


class StringLenValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = StringLenValidator(min_size=8, max_size=15)
        v("valid_string")

        with self.assertRaises(ValueError) as err_cm:
            v("short")
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Size of value is not in [8, 15]"
        assert err.args[1] == "short"

        with self.assertRaises(ValueError) as err_cm:
            v("very_long_string_that_is_too_long")
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Size of value is not in [8, 15]"
        assert err.args[1] == "very_long_string_that_is_too_long"

        iv = ~v
        iv("short")
        iv("very_long_string_that_is_too_long")

        with self.assertRaises(ValueError) as err_cm:
            iv("wrong_string")
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Size of value is in [8, 15]"
        assert err.args[1] == "wrong_string"


class StringRegexValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = StringRegexValidator(r"^[a-z]{5}$")
        v("valid")

        with self.assertRaises(ValueError) as err_cm:
            v("WRONG")
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert (
            err.args[0] == "Value does not match the regex pattern ^[a-z]{5}$"
        )
        assert err.args[1] == "WRONG"

        iv = ~v
        iv("VALID")

        with self.assertRaises(ValueError) as err_cm:
            iv("wrong")
        err_wr = err_cm.exception
        err = err_wr.args[0]
        assert err.args[0] == "Value matches the regex pattern ^[a-z]{5}$"
        assert err.args[1] == "wrong"
