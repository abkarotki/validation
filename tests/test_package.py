from unittest import TestCase

import validation as package
import validation.base
import validation.contrib.errors
import validation.errors


class PackageTestCase(TestCase):
    def test_package(self):
        self.assertTrue(package.NAME)
        self.assertTrue(package.VERSION)
        self.assertTrue(package.PY_VERSION)
        self.assertTrue(package.AUTHOR)
        self.assertTrue(package.AUTHOR_EMAIL)

    def test_the_error_visitor_is_exported(self):
        self.assertIn("ErrorVisitor", package.__all__)
        self.assertIs(package.ErrorVisitor, validation.errors.ErrorVisitor)

    def test_explain_error_is_exported(self):
        self.assertIn("explain_error", package.__all__)
        self.assertIs(package.explain_error, validation.base.explain_error)

    def test_unknown_lives_in_the_errors_module(self):
        self.assertTrue(hasattr(validation.errors, "UNKNOWN"))

    def test_the_contrib_errors_export_violation_and_its_builder(self):
        self.assertEqual(
            set(validation.contrib.errors.__all__),
            {"Violation", "ViolationBuilder"},
        )
        self.assertTrue(hasattr(validation.contrib.errors, "Violation"))
        self.assertTrue(hasattr(validation.contrib.errors, "ViolationBuilder"))

    def test_the_old_error_types_are_not_exported(self):
        self.assertNotIn("ValidationError", package.__all__)
        self.assertNotIn("Violation", package.__all__)
        self.assertFalse(hasattr(package, "ValidationError"))
        self.assertFalse(hasattr(package, "Violation"))
