import typing as t
from unittest import TestCase

from validation import BaseValueValidator

if t.TYPE_CHECKING:
    ...


class TstValidValidator(BaseValueValidator):
    def validate(self, value: t.Any): ...


class TstInvalidValidator(BaseValueValidator):
    def validate(self, value: t.Any):
        raise ValueError("failed validator error message", self, value)


def tst_validation_func(value: t.Any):
    pass


def tst_validation_func_invalid(value: t.Any):
    raise ValueError(
        "validation func error message", tst_validation_func_invalid, value
    )


class TestBaseValidator(TestCase):
    def test_common_usage(self):
        v = TstValidValidator()
        v(True)

    def test_clone(self):
        v = TstValidValidator()
        v2 = v.clone()
        assert id(v) != id(v2)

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
        assert err.args[0] == "Inverted validator"
        assert err.args[1] == iv
        assert err.args[2] is True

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
        assert err.args[0] == "failed validator error message"
        assert err.args[1] == v2
        assert err.args[2] is True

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
        err_wr = err_cm.exception
        err_1 = err_wr.args[0]
        assert err_1.args[0] == "failed validator error message"
        assert err_1.args[1] == v
        assert err_1.args[2] is True
        err_2 = err_wr.args[1]
        assert err_2.args[0] == "failed validator error message"
        assert err_2.args[1] == v2
        assert err_2.args[2] is True

    def test_conjoin_with_function(self):
        v = TstValidValidator()
        v.conjoin(tst_validation_func)
        v(True)

        v.conjoin(tst_validation_func_invalid)
        with self.assertRaises(ValueError) as err_cm:
            v(True)
        err = err_cm.exception
        assert err.args[0] == "validation func error message"
        assert err.args[1] == tst_validation_func_invalid
        assert err.args[2] is True

    def test_disjoin_with_function(self):
        v = TstInvalidValidator()
        v.disjoin(tst_validation_func)
        v(True)

    def test_disjoin_with_invalid_function(self):
        v = TstInvalidValidator()
        v.disjoin(tst_validation_func_invalid)

        with self.assertRaises(ValueError) as err_cm:
            v(True)
        err_wr = err_cm.exception

        err_1 = err_wr.args[0]
        assert err_1.args[0] == "failed validator error message"
        assert err_1.args[1] == v
        assert err_1.args[2] is True

        err_2 = err_wr.args[1]
        assert err_2.args[0] == "validation func error message"
        assert err_2.args[1] == tst_validation_func_invalid
        assert err_2.args[2] is True
