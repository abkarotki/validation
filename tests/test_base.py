import typing as t
from unittest import TestCase

from validation import BaseValueValidator, ValidationError

if t.TYPE_CHECKING:
    ...


class TstValidValidator(BaseValueValidator):
    def validate(self, value: t.Any): ...


class TstInvalidValidator(BaseValueValidator):
    def validate(self, value: t.Any):
        self.fail(value, "failed validator error message")


def tst_validation_func(value: t.Any):
    pass


def tst_validation_func_invalid(value: t.Any):
    raise ValueError("validation func error message", value)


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

        self.assertNotEqual(id(v), id(iv))

        with self.assertRaises(ValidationError) as err_cm:
            iv(True)
        violation = err_cm.exception.violation
        self.assertEqual(violation.rule, f"not_{v.name}")
        self.assertEqual(violation.message, "Inverted validator")
        self.assertEqual(violation.value_type, "bool")
        self.assertEqual(violation.path, ())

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
        with self.assertRaises(ValidationError) as err_cm:
            v(True)
        violation = err_cm.exception.violation
        self.assertEqual(violation.rule, v2.name)
        self.assertEqual(violation.message, "failed validator error message")
        self.assertEqual(violation.value_type, "bool")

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
        v1 = TstInvalidValidator().named("first")
        v2 = TstInvalidValidator().named("second")
        v = v1 | v2
        with self.assertRaises(ValidationError) as err_cm:
            v(True)
        violation = err_cm.exception.violation
        self.assertEqual(violation.rule, "first")
        self.assertEqual(
            [a.rule for a in violation.alternatives], ["first", "second"]
        )
        for alt in violation.alternatives:
            self.assertEqual(alt.message, "failed validator error message")
            self.assertEqual(alt.value_type, "bool")

    def test_conjoin_with_function(self):
        v = TstValidValidator()
        v.conjoin(tst_validation_func)
        v(True)

        v.conjoin(tst_validation_func_invalid)
        with self.assertRaises(ValidationError) as err_cm:
            v(True)
        violation = err_cm.exception.violation
        self.assertEqual(violation.rule, "tst_validation_func_invalid")
        self.assertEqual(violation.message, "validation func error message")
        self.assertEqual(violation.value_type, "bool")

    def test_disjoin_with_function(self):
        v = TstInvalidValidator()
        v.disjoin(tst_validation_func)
        v(True)

    def test_disjoin_with_invalid_function(self):
        v = TstInvalidValidator().named("first")
        v.disjoin(tst_validation_func_invalid)

        with self.assertRaises(ValidationError) as err_cm:
            v(True)
        violation = err_cm.exception.violation

        self.assertEqual(violation.rule, "first")
        self.assertEqual(
            [a.rule for a in violation.alternatives],
            ["first", "tst_validation_func_invalid"],
        )
        self.assertEqual(
            violation.alternatives[1].message, "validation func error message"
        )
