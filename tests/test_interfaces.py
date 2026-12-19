import typing
from unittest import TestCase

from validation.interfaces import ValidatorInterface

if typing.TYPE_CHECKING:
    ...


class InterfacesTestCase(TestCase):
    tst_obj: ValidatorInterface

    def setUp(self) -> None:
        self.tst_obj = ValidatorInterface()

    def test_call(self):
        with self.assertRaises(NotImplementedError):
            self.tst_obj(None)

    def test___and__(self):
        with self.assertRaises(NotImplementedError):
            self.tst_obj & ValidatorInterface()

    def test___or__(self):
        with self.assertRaises(NotImplementedError):
            self.tst_obj | ValidatorInterface()

    def test___invert__(self):
        with self.assertRaises(NotImplementedError):
            ~self.tst_obj

    def test_the_mutators_are_not_part_of_the_interface(self):
        removed = (
            "clone",
            "conjoin",
            "disjoin",
            "invert",
            "set_final",
            "__iand__",
            "__ior__",
        )

        present = [n for n in removed if hasattr(ValidatorInterface, n)]

        self.assertEqual(present, [])
