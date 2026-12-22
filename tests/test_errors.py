import importlib
from unittest import TestCase

import validation
import validation.base
import validation.errors
from validation.errors import UNKNOWN


class ModuleContentTestCase(TestCase):
    def test_validation_error_is_in_no_module(self):
        for name in (
            "validation",
            "validation.errors",
            "validation.base",
            "validation.common",
            "validation.structural",
            "validation.contrib.reports",
            "validation.contrib.reports.interfaces",
            "validation.contrib.reports.violation",
        ):
            with self.subTest(module=name):
                module = importlib.import_module(name)
                self.assertFalse(hasattr(module, "ValidationError"))

    def test_the_errors_module_lists_unknown_only(self):
        self.assertIn("UNKNOWN", validation.errors.__all__)
        self.assertNotIn("ErrorVisitor", validation.errors.__all__)
        self.assertNotIn("Violation", validation.errors.__all__)

    def test_the_errors_module_keeps_the_result_type(self):
        self.assertTrue(hasattr(validation.errors, "ResultType"))

    def test_unknown_is_a_marker_that_is_not_none(self):
        self.assertIsNotNone(UNKNOWN)
        self.assertIs(validation.errors.UNKNOWN, UNKNOWN)
        self.assertEqual(repr(UNKNOWN), "UNKNOWN")

    def test_the_visitor_is_no_longer_in_the_core(self):
        self.assertFalse(hasattr(validation.errors, "ErrorVisitor"))
        self.assertFalse(hasattr(validation, "ErrorVisitor"))
        with self.assertRaises(ImportError):
            from validation import ErrorVisitor  # noqa: F401

    def test_explain_error_does_not_exist(self):
        self.assertFalse(hasattr(validation, "explain_error"))
        self.assertFalse(hasattr(validation.base, "explain_error"))
        self.assertNotIn("explain_error", validation.base.__all__)

    def test_accept_own_does_not_exist(self):
        for cls in (
            validation.BaseValidator,
            validation.NotValidator,
            validation.AnyOfValidator,
            validation.TupleValidator,
            validation.DictValidator,
        ):
            with self.subTest(cls=cls.__name__):
                self.assertFalse(hasattr(cls, "_accept_own"))

    def test_the_old_contrib_errors_package_does_not_import(self):
        with self.assertRaises(ImportError):
            importlib.import_module("validation.contrib.errors")
