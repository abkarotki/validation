import typing as t
from unittest import TestCase

from validation import BaseValidator, BaseValueValidator, MapValidator
from validation.errors import ErrorVisitor

if t.TYPE_CHECKING:
    ...


class TstValidValidator(BaseValueValidator):
    def validate(self, value: t.Any): ...


class TstInvalidValidator(BaseValueValidator):
    def validate(self, value: t.Any):
        raise ValueError(self.ERR_CODE, self, value, "detail")


class OtherInvalidValidator(BaseValueValidator):
    def validate(self, value: t.Any):
        raise ValueError(self.ERR_CODE, self, value)


class HelloWorldValidator(BaseValueValidator):
    def validate(self, value: t.Any): ...


class Plain(BaseValueValidator):
    def validate(self, value: t.Any): ...


class ExplicitCodeValidator(BaseValueValidator):
    ERR_CODE = "MY_CODE"

    def validate(self, value: t.Any): ...


class ExplicitRuleValidator(BaseValueValidator):
    rule_name = "my_rule"

    def validate(self, value: t.Any): ...


class OwnError(ValueError):
    pass


PLAIN_ERROR = ValueError("plain message")
OWN_ERROR = OwnError("own message")


def tst_validation_func(value: t.Any):
    pass


def tst_validation_func_invalid(value: t.Any):
    raise PLAIN_ERROR


def tst_validation_func_own_error(value: t.Any):
    raise OWN_ERROR


class CountingValidator(BaseValueValidator):
    """Counts the calls of everything that builds a report."""

    def __init__(self, fail: bool = False):
        self.should_fail = fail
        self.report_calls = 0
        self.runs = 0

    def __call__(self, value: t.Any):
        self.runs += 1
        super().__call__(value)

    def validate(self, value: t.Any):
        if self.should_fail:
            raise ValueError(self.ERR_CODE, self, value)

    def explain(self, err: ValueError, visitor: ErrorVisitor[t.Any]) -> t.Any:
        self.report_calls += 1
        return super().explain(err, visitor)

    def accept(self, visitor: ErrorVisitor[t.Any], err: ValueError) -> t.Any:
        self.report_calls += 1
        return super().accept(visitor, err)

    def _accept_own(
        self, visitor: ErrorVisitor[t.Any], err: ValueError
    ) -> t.Any:
        self.report_calls += 1
        return super()._accept_own(visitor, err)

    def describe(self, err: ValueError) -> str:
        self.report_calls += 1
        return super().describe(err)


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

    def test_a_failed_leaf_raises_exactly_a_value_error(self):
        v = TstInvalidValidator()

        with self.assertRaises(ValueError) as err_cm:
            v(True)

        self.assertIs(type(err_cm.exception), ValueError)
        self.assertEqual(
            err_cm.exception.args, ("TST_INVALID", v, True, "detail")
        )

    def test_inverted_validator(self):
        v = TstValidValidator()
        iv = ~v

        self.assertNotEqual(id(v), id(iv))

        with self.assertRaises(ValueError) as err_cm:
            iv(True)
        self.assertIs(type(err_cm.exception), ValueError)
        self.assertEqual(err_cm.exception.args, ("INVERTED", iv, True))

    def test_inverted_validator_passes_when_the_inner_one_fails(self):
        iv = ~TstInvalidValidator()
        iv(True)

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
        self.assertEqual(
            err_cm.exception.args, ("TST_INVALID", v2, True, "detail")
        )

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

    def test_disjoin_invalid_invalid_raises_any_of_with_every_error(self):
        v1 = TstInvalidValidator()
        v2 = TstInvalidValidator()
        v = v1 | v2

        with self.assertRaises(ValueError) as err_cm:
            v(True)

        err = err_cm.exception
        self.assertIs(type(err), ValueError)
        self.assertEqual(err.args[:3], ("ANY_OF", v, True))
        self.assertEqual(len(err.args), 3 + 2)
        conjunction_err, err2 = err.args[3:]
        self.assertEqual(
            conjunction_err.args, ("TST_INVALID", v, True, "detail")
        )
        self.assertEqual(err2.args, ("TST_INVALID", v2, True, "detail"))

    def test_any_of_errors_follow_the_order_of_the_alternatives(self):
        second = OtherInvalidValidator()
        v = TstInvalidValidator()
        v |= second
        v |= tst_validation_func_invalid

        with self.assertRaises(ValueError) as err_cm:
            v("x")

        errors = err_cm.exception.args[3:]
        self.assertEqual(len(errors), 3)
        self.assertEqual(errors[0].args[0], "TST_INVALID")
        self.assertEqual(errors[1].args[0], "OTHER_INVALID")
        self.assertIs(errors[1].args[1], second)
        self.assertIs(errors[2], PLAIN_ERROR)

    def test_conjoin_with_function(self):
        v = TstValidValidator()
        v.conjoin(tst_validation_func)
        v(True)

        v.conjoin(tst_validation_func_invalid)
        with self.assertRaises(ValueError) as err_cm:
            v(True)
        self.assertIs(err_cm.exception, PLAIN_ERROR)

    def test_conjoin_with_function_keeps_its_own_error_class(self):
        v = TstValidValidator() & tst_validation_func_own_error

        with self.assertRaises(OwnError) as err_cm:
            v(True)

        self.assertIs(err_cm.exception, OWN_ERROR)

    def test_disjoin_with_function(self):
        v = TstInvalidValidator()
        v.disjoin(tst_validation_func)
        v(True)

    def test_disjoin_with_invalid_function_keeps_its_error_as_it_is(self):
        v = TstInvalidValidator()
        v.disjoin(tst_validation_func_invalid)
        v.disjoin(tst_validation_func_own_error)

        with self.assertRaises(ValueError) as err_cm:
            v(True)

        err = err_cm.exception
        self.assertEqual(err.args[0], "ANY_OF")
        self.assertIs(err.args[4], PLAIN_ERROR)
        self.assertIs(err.args[5], OWN_ERROR)

    def test_a_plain_error_of_a_validator_in_a_conjunction_passes_as_it_is(
        self,
    ):
        v = TstValidValidator() & TstInvalidValidator()
        with self.assertRaises(ValueError) as err_cm:
            v(True)
        self.assertIs(type(err_cm.exception), ValueError)


class ErrorCodesTestCase(TestCase):
    def test_the_base_constants(self):
        self.assertEqual(BaseValidator.ERR_INVERTED, "INVERTED")
        self.assertEqual(BaseValidator.ERR_ANY_OF, "ANY_OF")

    def test_the_code_is_derived_from_the_class_name(self):
        self.assertEqual(HelloWorldValidator.ERR_CODE, "HELLO_WORLD")
        self.assertEqual(TstInvalidValidator.ERR_CODE, "TST_INVALID")

    def test_a_class_name_without_the_suffix_is_kept_whole(self):
        self.assertEqual(Plain.ERR_CODE, "PLAIN")

    def test_the_rule_name_is_the_lowered_code(self):
        self.assertEqual(HelloWorldValidator.rule_name, "hello_world")
        self.assertEqual(HelloWorldValidator().name, "hello_world")

    def test_an_explicit_code_is_kept_and_gives_the_rule_name(self):
        self.assertEqual(ExplicitCodeValidator.ERR_CODE, "MY_CODE")
        self.assertEqual(ExplicitCodeValidator.rule_name, "my_code")

    def test_an_explicit_rule_name_is_kept(self):
        self.assertEqual(ExplicitRuleValidator.rule_name, "my_rule")
        self.assertEqual(ExplicitRuleValidator().name, "my_rule")
        self.assertEqual(ExplicitRuleValidator.ERR_CODE, "EXPLICIT_RULE")

    def test_a_subclass_of_a_subclass_derives_its_own_code(self):
        class SubHelloValidator(HelloWorldValidator):
            pass

        self.assertEqual(SubHelloValidator.ERR_CODE, "SUB_HELLO")
        self.assertEqual(SubHelloValidator.rule_name, "sub_hello")

    def test_the_map_key_constant(self):
        from validation.structural import MapItemsValidator

        self.assertEqual(MapItemsValidator.ERR_MAP_KEY, "MAP_KEY")
        self.assertEqual(MapItemsValidator.ERR_CODE, "MAP_VALUE")


class ReservedCodesTestCase(TestCase):
    def test_a_class_name_deriving_a_reserved_code_is_rejected(self):
        with self.assertRaises(TypeError):

            class AnyOfValidator(BaseValueValidator):
                def validate(self, value: t.Any): ...

        with self.assertRaises(TypeError):

            class InvertedValidator(BaseValueValidator):
                def validate(self, value: t.Any): ...

    def test_an_explicit_reserved_code_is_rejected(self):
        with self.assertRaises(TypeError):

            class Some(BaseValueValidator):
                ERR_CODE = "ANY_OF"

                def validate(self, value: t.Any): ...

        with self.assertRaises(TypeError):

            class Other(BaseValueValidator):
                ERR_CODE = BaseValidator.ERR_INVERTED

                def validate(self, value: t.Any): ...

    def test_other_codes_are_fine(self):
        class AnyValidator(BaseValueValidator):
            def validate(self, value: t.Any): ...

        class Explicit(BaseValueValidator):
            ERR_CODE = "ANY_OF_THEM"

            def validate(self, value: t.Any): ...

        self.assertEqual(AnyValidator.ERR_CODE, "ANY")
        self.assertEqual(Explicit.ERR_CODE, "ANY_OF_THEM")


class NamedTestCase(TestCase):
    def test_name_defaults_to_the_rule_name(self):
        self.assertEqual(TstInvalidValidator().name, "tst_invalid")

    def test_own_name_is_none_until_named(self):
        v = TstInvalidValidator()

        self.assertIsNone(v.own_name)
        self.assertEqual(v.named("x").own_name, "x")
        self.assertIsNone(v.own_name)

    def test_named_returns_a_clone_with_the_new_name(self):
        v = TstInvalidValidator()

        named = v.named("x")

        self.assertIsNot(named, v)
        self.assertEqual(named.name, "x")

    def test_named_leaves_the_original(self):
        v = TstInvalidValidator()
        v.named("x")
        self.assertEqual(v.name, "tst_invalid")

    def test_named_works_on_a_final_validator(self):
        v = TstInvalidValidator()
        v.set_final()
        self.assertEqual(v.named("x").name, "x")

    def test_named_keeps_the_rule_name_class_attribute(self):
        named = TstInvalidValidator().named("x")
        self.assertEqual(named.rule_name, "tst_invalid")


class NoCostOnValidDataTestCase(TestCase):
    def test_valid_values_build_no_report(self):
        def alone() -> tuple[CountingValidator, ...]:
            v = CountingValidator()
            v(1)
            return (v,)

        def as_a_member_of_a_conjunction() -> tuple[CountingValidator, ...]:
            v = CountingValidator()
            outer = TstValidValidator()
            outer &= v
            outer(1)
            return (v,)

        def with_a_conjunct() -> tuple[CountingValidator, ...]:
            v = CountingValidator()
            v &= TstValidValidator()
            v(1)
            return (v,)

        def inverted() -> tuple[CountingValidator, ...]:
            v = CountingValidator(fail=True)
            v.invert()
            v(1)
            return (v,)

        def as_the_passing_alternative() -> tuple[CountingValidator, ...]:
            first = CountingValidator(fail=True)
            second = CountingValidator()
            first |= second
            first(1)
            return (first, second)

        cases = (
            alone,
            as_a_member_of_a_conjunction,
            with_a_conjunct,
            inverted,
            as_the_passing_alternative,
        )
        for case in cases:
            with self.subTest(case=case.__name__):
                for v in case():
                    self.assertEqual(v.runs, 1)
                    self.assertEqual(v.report_calls, 0)

    def test_a_failure_builds_no_report_either(self):
        v = CountingValidator(fail=True)
        with self.assertRaises(ValueError):
            v(1)
        with self.assertRaises(ValueError):
            (CountingValidator(fail=True) | v)(1)
        with self.assertRaises(ValueError):
            MapValidator(v, v)({1: 2})

        self.assertEqual(v.report_calls, 0)

    def test_a_report_calls_accept_and_describe_once_asked(self):
        v = CountingValidator(fail=True)
        with self.assertRaises(ValueError) as err_cm:
            v(1)

        class Visitor(ErrorVisitor[str]):
            def leaf(self, validator, err):
                return validator.describe(err)

        self.assertEqual(v.explain(err_cm.exception, Visitor()), "COUNTING")
        self.assertGreaterEqual(v.report_calls, 3)
