from importlib.resources import files
from unittest import TestCase

import validation as package
import validation.base
import validation.contrib.reports
import validation.contrib.reports.interfaces
import validation.errors


class PackageTestCase(TestCase):
    def test_package(self):
        self.assertTrue(package.NAME)
        self.assertTrue(package.VERSION)
        self.assertTrue(package.PY_VERSION)
        self.assertTrue(package.AUTHOR)
        self.assertTrue(package.AUTHOR_EMAIL)

    def test_the_package_is_marked_as_typed(self):
        self.assertTrue(files("validation").joinpath("py.typed").is_file())

    def test_the_error_visitor_is_not_exported(self):
        self.assertNotIn("ErrorVisitor", package.__all__)
        self.assertFalse(hasattr(package, "ErrorVisitor"))

    def test_explain_error_is_not_exported(self):
        self.assertNotIn("explain_error", package.__all__)
        self.assertFalse(hasattr(package, "explain_error"))

    def test_the_error_visitor_lives_in_the_contrib_reports(self):
        self.assertTrue(hasattr(validation.contrib.reports.interfaces, "ErrorVisitor"))

    def test_unknown_lives_in_the_errors_module(self):
        self.assertTrue(hasattr(validation.errors, "UNKNOWN"))

    def test_the_contrib_reports_export_the_builders_and_the_violation(self):
        self.assertEqual(
            set(validation.contrib.reports.__all__),
            {
                "ReportBuilder",
                "JsonReportBuilder",
                "violation_schema",
                "Violation",
                "ViolationBuilder",
            },
        )
        self.assertTrue(hasattr(validation.contrib.reports, "Violation"))
        self.assertTrue(hasattr(validation.contrib.reports, "ViolationBuilder"))
        for name in ("ReportBuilder", "JsonReportBuilder", "violation_schema"):
            self.assertTrue(hasattr(validation.contrib.reports, name))

    def test_the_old_error_types_are_not_exported(self):
        self.assertNotIn("ValidationError", package.__all__)
        self.assertNotIn("Violation", package.__all__)
        self.assertFalse(hasattr(package, "ValidationError"))
        self.assertFalse(hasattr(package, "Violation"))
