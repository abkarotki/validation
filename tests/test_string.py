import typing as t
from unittest import TestCase

from validation import StringRegexValidator, ValidationError

if t.TYPE_CHECKING:
    ...


class StringRegexValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = StringRegexValidator(r"^[a-z]{5}$")
        v("valid")

        with self.assertRaises(ValidationError) as err_cm:
            v("WRONG")
        err = err_cm.exception
        self.assertEqual(err.violation.rule, "regex")
        self.assertTrue(err.violation.message)
        self.assertEqual(err.violation.value_type, "str")
        self.assertEqual(err.violation.path, ())

        iv = ~v
        iv("VALID")

        with self.assertRaises(ValidationError) as err_cm:
            iv("wrong")
        err = err_cm.exception
        self.assertEqual(err.violation.rule, "not_regex")
        self.assertEqual(err.violation.message, "Inverted validator")
        self.assertEqual(err.violation.value_type, "str")
