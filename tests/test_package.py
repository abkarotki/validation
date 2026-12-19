from unittest import TestCase

import validation as package


class PackageTestCase(TestCase):
    def test_package(self):
        self.assertTrue(package.NAME)
        self.assertTrue(package.VERSION)
        self.assertTrue(package.PY_VERSION)
        self.assertTrue(package.AUTHOR)
        self.assertTrue(package.AUTHOR_EMAIL)
