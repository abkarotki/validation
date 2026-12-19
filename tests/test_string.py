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
        self.assertIs(type(err_cm.exception), ValueError)
        self.assertEqual(
            err_cm.exception.args, ("REGEX", v, "WRONG", r"^[a-z]{5}$")
        )

        iv = ~v
        iv("VALID")

        with self.assertRaises(ValueError) as err_cm:
            iv("wrong")
        self.assertEqual(err_cm.exception.args, ("INVERTED", iv, "wrong"))

    def test_code_and_rule(self):
        self.assertEqual(StringRegexValidator.ERR_CODE, "REGEX")
        self.assertEqual(StringRegexValidator("a").name, "regex")
