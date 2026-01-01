import typing
from unittest import TestCase

from validation.interfaces import ValidatorInterface, ValueValidatorInterface

if typing.TYPE_CHECKING:
    ...


class ValidatorInterfacesTestCase(TestCase):
    tst_obj: ValidatorInterface

    def setUp(self) -> None:
        self.tst_obj = ValidatorInterface()

    def test_call(self):
        with self.assertRaises(NotImplementedError):
            self.tst_obj(None)

    def test_clone(self):
        with self.assertRaises(NotImplementedError):
            self.tst_obj.clone()

    def test_conjoin(self):
        with self.assertRaises(NotImplementedError):
            self.tst_obj.conjoin(ValidatorInterface())

    def test_disjoin(self):
        with self.assertRaises(NotImplementedError):
            self.tst_obj.disjoin(ValidatorInterface())

    def test_invert(self):
        with self.assertRaises(NotImplementedError):
            self.tst_obj.invert()

    def test_set_final(self):
        with self.assertRaises(NotImplementedError):
            self.tst_obj.set_final()

    def test___and__(self):
        with self.assertRaises(NotImplementedError):
            self.tst_obj & ValidatorInterface()

    def test___iand__(self):
        with self.assertRaises(NotImplementedError):
            self.tst_obj &= ValidatorInterface()

    def test___or__(self):
        with self.assertRaises(NotImplementedError):
            self.tst_obj | ValidatorInterface()

    def test___ior__(self):
        with self.assertRaises(NotImplementedError):
            self.tst_obj |= ValidatorInterface()

    def test___invert__(self):
        with self.assertRaises(NotImplementedError):
            ~self.tst_obj


class ValueValidatorInterfacesTestCase(ValidatorInterfacesTestCase):
    tst_obj: ValueValidatorInterface

    def setUp(self) -> None:
        self.tst_obj = ValueValidatorInterface()

    def test_validate(self):
        with self.assertRaises(NotImplementedError):
            self.tst_obj.validate(None)

    def test_get_error_message(self):
        with self.assertRaises(NotImplementedError):
            self.tst_obj.get_error_message(None)

    def test_inverted_get_error_message(self):
        with self.assertRaises(NotImplementedError):
            self.tst_obj.get_inverted_error_message(None)
