import pickle
import typing as t
from unittest import TestCase

import validation
import validation.presets as vp
from validation import (
    AllOfValidator,
    AnyOfValidator,
    BaseValidator,
    BaseValueValidator,
    ListValidator,
    MapValidator,
    NotValidator,
    NumericValidator,
    SizeRangeValidator,
    SizeValidator,
    TypesValidator,
)
from validation.contrib.reports import Violation, ViolationBuilder
from validation.contrib.reports.interfaces import ErrorVisitor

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


class EvenValidator(BaseValueValidator):
    def validate(self, value: t.Any):
        if value % 2:
            raise ValueError(self.ERR_CODE, self, value)


class BigValidator(BaseValueValidator):
    def validate(self, value: t.Any):
        if value <= 10:
            raise ValueError(self.ERR_CODE, self, value)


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

    def accept(self, visitor: ErrorVisitor[t.Any], err: ValueError) -> t.Any:
        self.report_calls += 1
        return super().accept(visitor, err)

    def describe(self, err: ValueError) -> str:
        self.report_calls += 1
        return super().describe(err)


def error_of(v: t.Callable[[t.Any], None], value: t.Any) -> ValueError:
    try:
        v(value)
    except ValueError as err:
        return err
    raise AssertionError("the value passed")


def args_of(v: t.Callable[[t.Any], None], value: t.Any) -> t.Optional[tuple]:
    """The args of the error `v` raises on `value`, `None` if it passes."""
    try:
        v(value)
    except ValueError as err:
        return err.args
    return None


def code_of(v: t.Callable[[t.Any], None], value: t.Any) -> t.Optional[str]:
    args = args_of(v, value)
    return None if args is None else args[0]


def violation_of(v: BaseValidator, value: t.Any) -> Violation:
    try:
        v(value)
    except ValueError as err:
        return ViolationBuilder().visit(err, source=v)
    raise AssertionError("the value passed")


def non_negative() -> NumericValidator:
    return NumericValidator(min=0, is_min_included=True)


def is_titled(value: t.Any) -> None:
    if not str(value).istitle():
        raise PLAIN_ERROR


class TestBaseValidator(TestCase):
    def test_common_usage(self):
        v = TstValidValidator()
        v(True)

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

        self.assertIsNot(v, iv)
        self.assertIsInstance(iv, validation.NotValidator)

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

        self.assertIsNot(v, v1)
        self.assertIsNot(v, v2)
        self.assertIsInstance(v, validation.AllOfValidator)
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

    def test_conjoin_invalid_valid_fails_with_the_error_of_the_first(self):
        v1 = TstInvalidValidator()
        v = v1 & TstValidValidator()

        self.assertEqual(args_of(v, True), ("TST_INVALID", v1, True, "detail"))

    def test_disjoin_invalid_valid(self):
        v1 = TstInvalidValidator()
        v2 = TstValidValidator()
        v = v1 | v2

        self.assertIsNot(v, v1)
        self.assertIsNot(v, v2)
        self.assertIsInstance(v, validation.AnyOfValidator)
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
        err1, err2 = err.args[3:]
        self.assertEqual(err1.args, ("TST_INVALID", v1, True, "detail"))
        self.assertEqual(err2.args, ("TST_INVALID", v2, True, "detail"))

    def test_any_of_errors_follow_the_order_of_the_alternatives(self):
        second = OtherInvalidValidator()
        v = TstInvalidValidator() | second | tst_validation_func_invalid

        with self.assertRaises(ValueError) as err_cm:
            v("x")

        errors = err_cm.exception.args[3:]
        self.assertEqual(len(errors), 3)
        self.assertEqual(errors[0].args[0], "TST_INVALID")
        self.assertEqual(errors[1].args[0], "OTHER_INVALID")
        self.assertIs(errors[1].args[1], second)
        self.assertIs(errors[2], PLAIN_ERROR)

    def test_conjoin_with_function(self):
        v = TstValidValidator() & tst_validation_func
        v(True)

        v = v & tst_validation_func_invalid
        with self.assertRaises(ValueError) as err_cm:
            v(True)
        self.assertIs(err_cm.exception, PLAIN_ERROR)

    def test_conjoin_with_function_keeps_its_own_error_class(self):
        v = TstValidValidator() & tst_validation_func_own_error

        with self.assertRaises(OwnError) as err_cm:
            v(True)

        self.assertIs(err_cm.exception, OWN_ERROR)

    def test_disjoin_with_function(self):
        v = TstInvalidValidator() | tst_validation_func
        v(True)

    def test_disjoin_with_invalid_function_keeps_its_error_as_it_is(self):
        v = (
            TstInvalidValidator()
            | tst_validation_func_invalid
            | tst_validation_func_own_error
        )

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


class PrecedenceTestCase(TestCase):
    def test_a_negated_validator_in_a_conjunction_is_negated_alone(self):
        v = (~vp.str_type_validator) & non_negative()

        v(5)
        self.assertEqual(code_of(v, -5), "RANGE")
        self.assertEqual(code_of(v, "a"), "INVERTED")

    def test_a_disjunction_in_a_conjunction_is_checked_by_the_conjunct(self):
        v = (vp.int_type_validator | vp.str_type_validator) & non_negative()

        v(5)
        self.assertEqual(code_of(v, -5), "RANGE")
        with self.assertRaises((ValueError, TypeError)):
            v("a")

    def test_a_disjunction_in_a_conjunction_with_a_failing_conjunct(self):
        v = (vp.int_type_validator | vp.str_type_validator) & SizeValidator(3)

        v("abc")
        self.assertEqual(code_of(v, "a"), "SIZE")

    def test_a_disjunct_that_is_negated_is_negated_alone(self):
        v = (~TstValidValidator()) | BigValidator()

        v(11)
        with self.assertRaises(ValueError) as err_cm:
            v(2)
        self.assertEqual(err_cm.exception.args[0], "ANY_OF")
        self.assertEqual(err_cm.exception.args[3].args[0], "INVERTED")

    def test_the_negation_of_a_disjunction_is_the_negation_of_the_whole(self):
        v = ~(EvenValidator() | BigValidator())

        v(3)
        self.assertEqual(code_of(v, 2), "INVERTED")
        self.assertEqual(code_of(v, 11), "INVERTED")


class NodesTestCase(TestCase):
    def test_a_chain_of_conjunctions_is_one_node(self):
        a, b, c = EvenValidator(), BigValidator(), TstValidValidator()

        v = a & b & c

        self.assertIs(type(v), validation.AllOfValidator)
        self.assertEqual(v.members, (a, b, c))

    def test_a_chain_of_disjunctions_is_one_node(self):
        a, b, c = EvenValidator(), BigValidator(), TstValidValidator()

        v = a | b | c

        self.assertIs(type(v), validation.AnyOfValidator)
        self.assertEqual(v.members, (a, b, c))

    def test_a_named_node_is_not_flattened(self):
        a, b, c = EvenValidator(), BigValidator(), TstValidValidator()
        named_all = (a & b).named("ab")
        named_any = (a | b).named("ab")

        conj = named_all & c
        disj = named_any | c

        self.assertEqual(len(conj.members), 2)
        self.assertIs(conj.members[0], named_all)
        self.assertEqual(len(disj.members), 2)
        self.assertIs(disj.members[0], named_any)

    def test_a_node_of_another_kind_is_not_flattened(self):
        a, b, c = EvenValidator(), BigValidator(), TstValidValidator()

        conj = (a | b) & c
        disj = (a & b) | c

        self.assertIs(type(conj), validation.AllOfValidator)
        self.assertEqual(len(conj.members), 2)
        self.assertIsInstance(conj.members[0], validation.AnyOfValidator)
        self.assertIs(type(disj), validation.AnyOfValidator)
        self.assertEqual(len(disj.members), 2)
        self.assertIsInstance(disj.members[0], validation.AllOfValidator)

    def test_a_structural_validator_is_not_flattened(self):
        lst = ListValidator(vp.int_type_validator)
        size = SizeRangeValidator(max=3)

        v = lst & size

        self.assertIs(type(v), validation.AllOfValidator)
        self.assertEqual(len(v.members), 2)
        self.assertIs(v.members[0], lst)
        self.assertIs(v.members[1], size)

    def test_a_double_negation_of_an_unnamed_validator_is_the_validator(self):
        a = EvenValidator()

        self.assertIs(~~a, a)

    def test_a_double_negation_of_a_node_is_the_node(self):
        a = EvenValidator() | BigValidator()

        self.assertIs(~~a, a)

    def test_a_negation_is_a_not_node_over_its_member(self):
        a = EvenValidator()

        v = ~a

        self.assertIs(type(v), validation.NotValidator)
        self.assertIs(v._member, a)

    def test_a_negation_of_a_named_validator_is_still_a_negation(self):
        named = EvenValidator().named("even")

        v = ~~named

        v(2)
        self.assertEqual(code_of(v, 3), "EVEN")

    def test_the_nodes_are_exported(self):
        from validation import base

        for name in ("AllOfValidator", "AnyOfValidator", "NotValidator"):
            with self.subTest(name=name):
                self.assertIs(getattr(validation, name), getattr(base, name))
                self.assertTrue(
                    issubclass(getattr(validation, name), BaseValidator)
                )

    def test_the_n_ary_conjunction_runs_the_members_in_order(self):
        calls: list[str] = []

        def member(name: str, fail: bool = False) -> t.Callable[[t.Any], None]:
            def check(value: t.Any) -> None:
                calls.append(name)
                if fail:
                    raise PLAIN_ERROR

            return check

        v = validation.AllOfValidator(
            member("a"), member("b"), member("c", fail=True), member("d")
        )

        with self.assertRaises(ValueError) as err_cm:
            v(1)

        self.assertIs(err_cm.exception, PLAIN_ERROR)
        self.assertEqual(calls, ["a", "b", "c"])

    def test_the_n_ary_conjunction_of_passing_members_passes(self):
        v = validation.AllOfValidator(
            EvenValidator(), BigValidator(), tst_validation_func, Plain()
        )

        v(12)
        self.assertEqual(code_of(v, 4), "BIG")
        self.assertEqual(len(v.members), 4)

    def test_the_n_ary_disjunction_stops_at_the_first_passing_member(self):
        calls: list[str] = []

        def failing(value: t.Any) -> None:
            calls.append("failing")
            raise PLAIN_ERROR

        def passing(value: t.Any) -> None:
            calls.append("passing")

        def never(value: t.Any) -> None:
            calls.append("never")

        v = validation.AnyOfValidator(failing, passing, never)

        v(1)

        self.assertEqual(calls, ["failing", "passing"])

    def test_a_member_can_be_a_function_on_either_side(self):
        left = vp.str_type_validator & is_titled
        titled: t.Any = is_titled  # a function on the left: __rand__
        right = titled & vp.str_type_validator

        for v in (left, right):
            with self.subTest(v=v):
                v("Abc")
                with self.assertRaises(ValueError):
                    v("abc")
                with self.assertRaises(ValueError):
                    v(5)
        self.assertIs(left.members[1], is_titled)
        self.assertIs(right.members[0], is_titled)

    def test_a_function_on_the_left_runs_first(self):
        titled: t.Any = is_titled
        v = titled & vp.str_type_validator

        with self.assertRaises(ValueError) as err_cm:
            v(5)

        self.assertIs(err_cm.exception, PLAIN_ERROR)

    def test_a_function_is_a_disjunct_on_either_side(self):
        left = TstInvalidValidator() | tst_validation_func
        passing: t.Any = tst_validation_func  # a function on the left: __ror__
        failing: t.Any = tst_validation_func_invalid
        right = passing | TstInvalidValidator()
        both_fail = failing | TstInvalidValidator()

        left(1)
        right(1)
        self.assertIs(right.members[0], tst_validation_func)
        with self.assertRaises(ValueError) as err_cm:
            both_fail(1)
        self.assertEqual(err_cm.exception.args[0], "ANY_OF")
        self.assertIs(err_cm.exception.args[3], PLAIN_ERROR)


class SharingTestCase(TestCase):
    def test_a_node_holds_its_operands_not_copies(self):
        a, b = EvenValidator(), BigValidator()

        conj = a & b
        disj = a | b
        inv = ~a

        self.assertIs(conj.members[0], a)
        self.assertIs(conj.members[1], b)
        self.assertIs(disj.members[0], a)
        self.assertIs(disj.members[1], b)
        self.assertIs(inv._member, a)

    def test_the_operands_are_unchanged_after_combining(self):
        a, b = EvenValidator(), BigValidator()
        lst = ListValidator(vp.int_type_validator)
        members_before = lst.members

        a & b
        a | b
        ~a
        a.named("x")
        lst & SizeRangeValidator(max=2)
        lst | a

        self.assertEqual(a.name, "even")
        self.assertIsNone(a.own_name)
        self.assertEqual(b.name, "big")
        a(2)
        self.assertEqual(code_of(a, 3), "EVEN")
        b(11)
        self.assertEqual(code_of(b, 3), "BIG")
        self.assertEqual(lst.members, members_before)
        lst([1, 2, 3])
        self.assertEqual(code_of(lst, "x"), "TYPE")

    def test_one_operand_serves_several_trees(self):
        shared = EvenValidator()

        conj = shared & BigValidator()
        disj = shared | BigValidator()
        inv = ~shared

        conj(12)
        self.assertEqual(code_of(conj, 3), "EVEN")
        disj(11)
        disj(2)
        self.assertEqual(code_of(disj, 3), "ANY_OF")
        inv(3)
        self.assertEqual(code_of(inv, 2), "INVERTED")
        self.assertIs(conj.members[0], disj.members[0])


class NoMutatorsTestCase(TestCase):
    REMOVED = (
        "conjoin",
        "disjoin",
        "invert",
        "set_final",
        "clone",
        "__iand__",
        "__ior__",
        "_is_plain",
        "_is_final",
        "_is_direct",
        "_conjoined",
        "_disjoined",
        "__setstate__",
    )

    def test_no_validator_has_a_mutator(self):
        validators: dict[str, t.Any] = {
            "leaf": EvenValidator(),
            "preset": vp.int_type_validator,
            "all_of": EvenValidator() & BigValidator(),
            "any_of": EvenValidator() | BigValidator(),
            "not": ~EvenValidator(),
            "list": ListValidator(vp.int_type_validator),
            "named": EvenValidator().named("x"),
        }
        for kind, v in validators.items():
            with self.subTest(kind=kind):
                present = [n for n in self.REMOVED if hasattr(v, n)]
                self.assertEqual(present, [])

    def test_the_base_classes_have_no_mutator(self):
        for cls in (BaseValidator, BaseValueValidator):
            with self.subTest(cls=cls.__name__):
                present = [n for n in self.REMOVED if hasattr(cls, n)]
                self.assertEqual(present, [])

    def test_an_in_place_and_rebinds_a_new_validator(self):
        original = EvenValidator()
        v = original

        v &= BigValidator()

        self.assertIsNot(v, original)
        original(2)
        self.assertEqual(code_of(v, 2), "BIG")

    def test_an_in_place_or_rebinds_a_new_validator(self):
        original = EvenValidator()
        v = original

        v |= BigValidator()

        self.assertIsNot(v, original)
        self.assertEqual(code_of(original, 3), "EVEN")
        self.assertEqual(code_of(v, 3), "ANY_OF")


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

    def test_named_returns_a_new_object_with_the_new_name(self):
        v = TstInvalidValidator()

        named = v.named("x")

        self.assertIsNot(named, v)
        self.assertEqual(named.name, "x")

    def test_named_leaves_the_original(self):
        v = TstInvalidValidator()
        v.named("x")
        self.assertEqual(v.name, "tst_invalid")

    def test_named_keeps_the_rule_name_class_attribute(self):
        named = TstInvalidValidator().named("x")
        self.assertEqual(named.rule_name, "tst_invalid")

    def test_named_of_every_node_is_a_new_object_of_the_same_class(self):
        a, b = EvenValidator(), BigValidator()
        nodes: dict[str, BaseValidator] = {
            "leaf": a,
            "all_of": a & b,
            "any_of": a | b,
            "not": ~a,
            "list": ListValidator(vp.int_type_validator),
        }
        for kind, node in nodes.items():
            with self.subTest(kind=kind):
                named = node.named("x")

                self.assertIsNot(named, node)
                self.assertIs(type(named), type(node))
                self.assertEqual(named.own_name, "x")
                self.assertIsNone(node.own_name)

    def test_named_shares_the_members(self):
        a, b = EvenValidator(), BigValidator()

        for node in (a & b, a | b):
            with self.subTest(node=type(node).__name__):
                named = node.named("x")

                self.assertEqual(len(named.members), 2)
                self.assertIs(named.members[0], a)
                self.assertIs(named.members[1], b)

    def test_named_not_shares_its_member(self):
        a = EvenValidator()

        named = (~a).named("x")

        self.assertIs(named._member, a)

    def test_the_name_of_a_leaf_is_the_rule_of_its_violation(self):
        v = EvenValidator().named("parity")

        violation = violation_of(v, 3)

        self.assertEqual(violation.code, "EVEN")
        self.assertEqual(violation.rule, "parity")

    def test_the_name_of_a_negation_gives_the_not_rule(self):
        v = (~EvenValidator()).named("parity")

        violation = violation_of(v, 2)

        self.assertEqual(violation.code, "INVERTED")
        self.assertEqual(violation.rule, "not_parity")

    def test_a_negation_without_own_name_has_the_name_of_its_member(self):
        v = ~EvenValidator()

        self.assertIsNone(v.own_name)
        self.assertEqual(v.name, "even")
        self.assertEqual(violation_of(v, 2).rule, "not_even")
        self.assertEqual((~EvenValidator().named("n")).name, "n")

    def test_the_name_of_a_disjunction_is_the_rule_of_its_violation(self):
        v = (EvenValidator() | BigValidator()).named("size_or_parity")

        violation = violation_of(v, 3)

        self.assertEqual(violation.code, "ANY_OF")
        self.assertEqual(violation.rule, "size_or_parity")
        self.assertEqual(
            [a.rule for a in violation.alternatives], ["even", "big"]
        )

    def test_an_unnamed_disjunction_is_any_of(self):
        violation = violation_of(EvenValidator() | BigValidator(), 3)

        self.assertEqual(violation.rule, "any_of")

    def test_a_named_member_of_a_disjunction_keeps_its_name(self):
        v = EvenValidator().named("login") | BigValidator()

        violation = violation_of(v, 3)

        self.assertEqual(violation.code, "ANY_OF")
        self.assertEqual(violation.rule, "any_of")
        self.assertEqual(
            [a.rule for a in violation.alternatives], ["login", "big"]
        )

    def test_a_named_conjunction_in_a_disjunction_reports_its_members(self):
        named = (TypesValidator(int) & SizeValidator(1)).named("login")
        v = named | TypesValidator(str)

        violation = violation_of(v, 5.5)

        self.assertEqual(violation.rule, "any_of")
        self.assertEqual(
            [a.rule for a in violation.alternatives], ["type", "type"]
        )

    def test_a_conjunction_has_no_violations_of_its_own(self):
        v = (TypesValidator(str) & SizeValidator(1)).named("login")

        self.assertEqual(violation_of(v, 5).rule, "type")
        self.assertEqual(violation_of(v, "xy").rule, "size")


class NoCostOnValidDataTestCase(TestCase):
    def test_valid_values_build_no_report(self):
        def alone() -> tuple[CountingValidator, ...]:
            v = CountingValidator()
            v(1)
            return (v,)

        def as_a_member_of_a_conjunction() -> tuple[CountingValidator, ...]:
            v = CountingValidator()
            outer = TstValidValidator() & v
            outer(1)
            return (v,)

        def with_a_conjunct() -> tuple[CountingValidator, ...]:
            v = CountingValidator()
            outer = v & TstValidValidator()
            outer(1)
            return (v,)

        def inverted() -> tuple[CountingValidator, ...]:
            v = CountingValidator(fail=True)
            (~v)(1)
            return (v,)

        def as_the_passing_alternative() -> tuple[CountingValidator, ...]:
            first = CountingValidator(fail=True)
            second = CountingValidator()
            (first | second)(1)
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
            def visit_leaf(self, validator, err):
                return validator.describe(err)

        result = Visitor().visit(err_cm.exception, source=v)

        self.assertEqual(result, "COUNTING")
        self.assertEqual(v.report_calls, 2)


class NodeBehaviourTestCase(TestCase):
    def test_direct_without_disjunction(self):
        v = EvenValidator()

        self.assertIsNone(args_of(v, 2))
        self.assertEqual(args_of(v, 3), (v.ERR_CODE, v, 3))

    def test_inverted_without_disjunction(self):
        v = EvenValidator()
        iv = ~v

        self.assertIsNone(args_of(iv, 3))
        self.assertEqual(args_of(iv, 2), ("INVERTED", iv, 2))

    def test_direct_with_disjunction(self):
        even = EvenValidator()
        big = BigValidator()
        v = even | big

        self.assertIsNone(args_of(v, 2))
        self.assertIsNone(args_of(v, 11))
        with self.assertRaises(ValueError) as err_cm:
            v(3)
        args = err_cm.exception.args
        self.assertEqual(args[:3], ("ANY_OF", v, 3))
        self.assertEqual(len(args), 5)
        self.assertEqual(args[3].args, (even.ERR_CODE, even, 3))
        self.assertEqual(args[4].args, (big.ERR_CODE, big, 3))

    def test_inverted_with_disjunction(self):
        v = ~(EvenValidator() | BigValidator())

        self.assertIsNone(args_of(v, 3))
        self.assertEqual(args_of(v, 2), ("INVERTED", v, 2))
        self.assertEqual(args_of(v, 11), ("INVERTED", v, 11))

    def test_an_inverted_error_has_no_details(self):
        iv = ~EvenValidator()

        args = args_of(iv, 2)

        self.assertIsNotNone(args)
        self.assertEqual(len(t.cast(tuple, args)), 3)

    def test_a_conjoined_member_failure_is_reported_as_it_is(self):
        even = EvenValidator()
        member = BigValidator()
        v = even & member

        self.assertIsNone(args_of(v, 12))
        self.assertEqual(args_of(v, 4), (member.ERR_CODE, member, 4))
        self.assertEqual(args_of(v, 3), (even.ERR_CODE, even, 3))

    def test_a_member_or_plain_error_object_reaches_the_caller_as_is(self):
        for member, error in (
            (tst_validation_func_own_error, OWN_ERROR),
            (tst_validation_func_invalid, PLAIN_ERROR),
        ):
            with self.subTest(error=error):
                v = EvenValidator() & member

                with self.assertRaises(ValueError) as err_cm:
                    v(2)

                self.assertIs(err_cm.exception, error)

    def test_a_nested_negation_of_a_conjunction(self):
        v = ~(EvenValidator() & BigValidator())

        self.assertIsNone(args_of(v, 3))
        self.assertIsNone(args_of(v, 4))
        self.assertEqual(code_of(v, 12), "INVERTED")

    def test_a_leaf_is_called_through_its_validate(self):
        v = EvenValidator()

        self.assertIsNone(v(2))
        self.assertEqual(code_of(v, 3), v.ERR_CODE)

    def test_a_parent_call_still_runs_for_a_subclass_of_validate_only(self):
        class Wrapping(BaseValueValidator):
            calls = 0

            def __call__(self, value: t.Any):
                type(self).calls += 1
                self.validate(value)

            def validate(self, value: t.Any): ...

        class Child(Wrapping):
            def validate(self, value: t.Any):
                if value:
                    raise ValueError(self.ERR_CODE, self, value)

        v = Child()

        v(0)
        with self.assertRaises(ValueError):
            v(1)

        self.assertEqual(Child.calls, 2)

    def test_a_mixin_validate_before_an_aliased_base_runs_in_a_call(self):
        class Mixin:
            def validate(self, value: t.Any):
                raise ValueError("MIXIN", self, value)

        class Handler(Mixin, EvenValidator): ...

        v = Handler()

        self.assertEqual(code_of(v.validate, 2), "MIXIN")
        self.assertEqual(code_of(v, 2), "MIXIN")

    def test_a_subclass_overriding_nothing_is_called_through_validate(self):
        class Child(EvenValidator): ...

        v = Child()

        self.assertIsNone(v(2))
        self.assertEqual(args_of(v, 3), (v.ERR_CODE, v, 3))

    def test_a_subclass_overriding_validate_again_uses_the_new_one(self):
        class Odd(EvenValidator):
            def validate(self, value: t.Any):
                if not value % 2:
                    raise ValueError(self.ERR_CODE, self, value)

        v = Odd()

        self.assertIsNone(v(3))
        self.assertEqual(args_of(v, 2), (v.ERR_CODE, v, 2))

    def test_an_all_of_node_is_named_by_its_first_member(self):
        named = EvenValidator().named("even")

        self.assertEqual((named & BigValidator()).name, "even")
        self.assertEqual((BigValidator() & named).name, "big")
        self.assertEqual((EvenValidator() & BigValidator()).name, "even")

    def test_an_all_of_node_with_a_function_first_is_all_of(self):
        self.assertEqual(
            AllOfValidator(tst_validation_func, EvenValidator()).name,
            "all_of",
        )

    def test_an_empty_all_of_node_is_all_of(self):
        self.assertEqual(AllOfValidator().name, "all_of")

    def test_a_named_all_of_node_keeps_its_own_name(self):
        v = (EvenValidator() & BigValidator()).named("mine")

        self.assertEqual(v.name, "mine")

    def test_a_subclass_of_all_of_keeps_its_rule_name(self):
        class Chain(AllOfValidator): ...

        self.assertEqual(Chain(EvenValidator()).name, "chain")

    def test_a_double_negation_of_a_named_negation_is_a_negation(self):
        a = TypesValidator(int)
        n = (~a).named("x")

        nn = ~n

        self.assertIsNot(nn, a)
        self.assertIsInstance(nn, NotValidator)
        self.assertIs(nn._member, n)
        nn(1)
        self.assertEqual(violation_of(nn, "s").rule, "not_x")

    def test_a_negation_of_a_negation_of_a_function_is_a_node(self):
        nf = NotValidator(tst_validation_func_invalid)

        nn = ~nf

        self.assertIsInstance(nn, NotValidator)
        self.assertIs(nn._member, nf)
        self.assertEqual(code_of(nn, 1), "INVERTED")

    def test_a_negation_of_a_negation_subclass_wraps_it(self):
        class Special(NotValidator): ...

        s = Special(TypesValidator(int))

        nn = ~s

        self.assertIs(type(nn), NotValidator)
        self.assertIs(nn._member, s)

    def test_a_negation_of_a_plain_negation_is_its_member(self):
        a = TypesValidator(int)

        self.assertIs(~(~a), a)

    def test_conjunction_flattens_symmetrically(self):
        a, b, c = EvenValidator(), BigValidator(), TstValidValidator()
        for label, v in (
            ("right", a & (b & c)),
            ("left", (a & b) & c),
            ("chain", a & b & c),
        ):
            with self.subTest(grouping=label):
                self.assertIs(type(v), AllOfValidator)
                self.assertEqual(v.members, (a, b, c))

    def test_disjunction_flattens_symmetrically(self):
        a, b, c = EvenValidator(), BigValidator(), TstValidValidator()
        for label, v in (
            ("right", a | (b | c)),
            ("left", (a | b) | c),
            ("chain", a | b | c),
        ):
            with self.subTest(grouping=label):
                self.assertIs(type(v), AnyOfValidator)
                self.assertEqual(v.members, (a, b, c))

    def test_a_function_on_the_left_flattens_the_right_node(self):
        a, b = EvenValidator(), BigValidator()
        f: t.Any = tst_validation_func

        self.assertEqual((f & (a & b)).members, (f, a, b))
        self.assertEqual((f | (a | b)).members, (f, a, b))

    def test_two_nodes_flatten_into_four_members(self):
        a, b, c, d = (EvenValidator() for _ in range(4))

        self.assertEqual(((a & b) & (c & d)).members, (a, b, c, d))
        self.assertEqual(((a | b) | (c | d)).members, (a, b, c, d))

    def test_a_named_right_operand_is_not_flattened(self):
        a, b, c = EvenValidator(), BigValidator(), TstValidValidator()
        inner = (b & c).named("n")
        inner_any = (b | c).named("n")

        self.assertEqual((a & inner).members, (a, inner))
        self.assertEqual((a | inner_any).members, (a, inner_any))


class PickleTestCase(TestCase):
    def test_a_combined_tree_survives_pickling(self):
        v = (EvenValidator() & BigValidator()) | ~TstInvalidValidator()

        restored = pickle.loads(pickle.dumps(v))

        self.assertIsNot(restored, v)
        self.assertIs(type(restored), validation.AnyOfValidator)
        for value in (2, 3, 11, 12):
            with self.subTest(value=value):
                self.assertEqual(code_of(restored, value), code_of(v, value))

    def test_a_negation_survives_pickling(self):
        v = ~EvenValidator()

        restored = pickle.loads(pickle.dumps(v))

        self.assertIs(type(restored), validation.NotValidator)
        restored(3)
        self.assertEqual(code_of(restored, 2), "INVERTED")

    def test_a_named_node_survives_pickling(self):
        v = (EvenValidator() | BigValidator()).named("opt")

        restored = pickle.loads(pickle.dumps(v))

        self.assertEqual(restored.own_name, "opt")
        self.assertEqual(violation_of(restored, 3).rule, "opt")

    def test_a_list_validator_with_items_survives_pickling(self):
        v = ListValidator(
            vp.int_type_validator & non_negative(),
            SizeRangeValidator(max=3),
        )

        restored = pickle.loads(pickle.dumps(v))

        self.assertIs(type(restored), ListValidator)
        for value in ([1, 2], [1, -1], [1, 2, 3, 4], "x", []):
            with self.subTest(value=value):
                self.assertEqual(code_of(restored, value), code_of(v, value))
        restored([0, 1])
        self.assertEqual(code_of(restored, [1, -1]), "COLLECTION_ITEM")


class PublicMembersTestCase(TestCase):
    def test_the_members_of_the_nodes_are_public_and_read_only(self):
        a, b = TypesValidator(int), SizeValidator(1)
        for node in (AllOfValidator(a, b), AnyOfValidator(a, b)):
            with self.subTest(node=type(node).__name__):
                self.assertEqual(node.members, (a, b))
                with self.assertRaises(AttributeError):
                    setattr(node, "members", ())
