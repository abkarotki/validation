import typing as t
from unittest import TestCase

from validation import BaseValidator
from validation.interfaces import ValueTypeVar

if t.TYPE_CHECKING:
    ...


class TstValidValidator(BaseValidator[t.Any]):
    def validate(self, value: t.Any) -> bool:
        return True

    def get_error_message(self, value: ValueTypeVar) -> str:
        return "validator error message"

    def get_inverted_error_message(self, value: ValueTypeVar) -> str:
        return "inverted validator error message"


class TstInvalidValidator(BaseValidator[t.Any]):
    def validate(self, value: t.Any) -> bool:
        return False

    def get_error_message(self, value: t.Any) -> str:
        return "failed validator error message"

    def get_inverted_error_message(self, value: t.Any) -> str:
        return "inverted failed validator error message"


def tst_validation_func(value: t.Any):
    pass


def tst_validation_func_invalid(value: t.Any):
    raise AssertionError("validation func error message")


class TestBaseValidator(TestCase):
    def test_common_usage(self):
        v = TstValidValidator()
        v(True)

    def test_clone(self):
        v = TstValidValidator()
        v2 = v.clone()
        assert id(v) != id(v2)
        assert v.get_error_message("test") == v2.get_error_message("test")

    def test_set_final(self):
        v = TstValidValidator()
        v.set_final()

        with self.assertRaises(RuntimeError):
            v.conjoin(TstValidValidator())

        with self.assertRaises(RuntimeError):
            v.disjoin(TstValidValidator())

        with self.assertRaises(RuntimeError):
            v.invert()

    def test_inverted_validator(self):
        v = TstValidValidator()
        iv = ~v

        assert id(v) != id(iv)

        with self.assertRaises(ValueError) as err_cm:
            iv(True)
        err = err_cm.exception
        assert err.args[0] == "inverted validator error message"
        assert err.args[1] is True

    def test_conjoin_valid_valid(self):
        v1 = TstValidValidator()
        v2 = TstValidValidator()
        v = v1 & v2

        assert id(v) != id(v1) != id(v2)
        v(True)

    def test_self_conjoin(self):
        v = TstValidValidator()
        id_v = id(v)
        v &= TstValidValidator()
        assert id_v == id(v)
        v(True)

    def test_conjoin_valid_invalid(self):
        v1 = TstValidValidator()
        v2 = TstInvalidValidator()
        v = v1 & v2
        with self.assertRaises(ValueError) as err_cm:
            v(True)
        err = err_cm.exception
        assert err.args[0] == "Some of the conjunction validators failed"
        assert err.args[1] is True
        nested_err = err.args[2]
        assert nested_err.args[0] == "failed validator error message"
        assert nested_err.args[1] is True

    def test_disjoin_invalid_valid(self):
        v1 = TstInvalidValidator()
        v2 = TstValidValidator()
        v = v1 | v2

        assert id(v) != id(v1) != id(v2)
        v(True)

    def test_self_disjoin(self):
        v = TstInvalidValidator()
        id_v = id(v)
        v |= TstValidValidator()
        assert id_v == id(v)
        v(True)

    def test_disjoin_invalid_invalid(self):
        v1 = TstInvalidValidator()
        v2 = TstInvalidValidator()
        v = v1 | v2
        with self.assertRaises(ValueError) as err_cm:
            v(True)
        err = err_cm.exception
        assert err.args[0] == "All disjunction validators failed"
        assert err.args[1] is True
        nested_err = err.args[2]
        assert nested_err.args[0] == "failed validator error message"
        assert nested_err.args[1] is True

    def test_conjoin_with_function(self):
        v = TstValidValidator()
        v.conjoin(tst_validation_func)
        v(True)

        v.conjoin(tst_validation_func_invalid)
        with self.assertRaises(ValueError) as err_cm:
            v(True)
        err = err_cm.exception
        assert err.args[0] == "Some of the conjunction validators failed"
        assert err.args[1] is True

        nested_err = err.args[2]
        assert str(nested_err) == "validation func error message"

    def test_disjoin_with_function(self):
        v = TstInvalidValidator()
        v.disjoin(tst_validation_func)
        v(True)

    def test_disjoin_with_invalid_function(self):
        v = TstInvalidValidator()
        v.disjoin(tst_validation_func_invalid)

        with self.assertRaises(ValueError) as err_cm:
            v(True)
        err = err_cm.exception
        assert err.args[0] == "All disjunction validators failed"
        assert err.args[1] is True

        nested_err = err.args[2]
        assert nested_err.args[0] == ("failed validator error message")

        nested_err_2 = err.args[3]
        assert str(nested_err_2) == "validation func error message"
