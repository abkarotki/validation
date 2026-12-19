import pickle
import typing as t
from unittest import TestCase

import validation
import validation.errors
import validation.presets as vp
from validation import (
    BaseValueValidator,
    DictValidator,
    ListValidator,
    MapValidator,
    NoneValidator,
    NumericValidator,
    SetValidator,
    SizeRangeValidator,
    SizeValidator,
    StringRegexValidator,
    TupleValidator,
    TypesValidator,
    ValidationError,
    ValuesSetValidator,
    Violation,
)
from validation.structural import CollectionItemsValidator, DictValueValidator

SECRET = "s3cr3t-p4ssw0rd"


class FailingValidator(BaseValueValidator):
    def validate(self, value: t.Any) -> None:
        self.fail(value, "always fails")


class PlainRaisingValidator(BaseValueValidator):
    def validate(self, value: t.Any) -> None:
        raise ValueError("m", value)


class CustomRuleValidator(BaseValueValidator):
    rule_name = "custom"

    def validate(self, value: t.Any) -> None:
        self.fail(value, "custom fails")


def raising_plain(value: t.Any) -> None:
    raise ValueError("plain failure", value)


def raising_plain_no_args(value: t.Any) -> None:
    raise ValueError()


def _raise(validator: t.Callable[[t.Any], None], value: t.Any) -> Violation:
    try:
        validator(value)
    except ValidationError as err:
        return err.violation
    raise AssertionError("ValidationError was not raised")


def _same_violation(test: TestCase, left: Violation, right: Violation) -> None:
    test.assertEqual(left.rule, right.rule)
    test.assertEqual(left.message, right.message)
    test.assertEqual(left.path, right.path)
    test.assertEqual(left.value_type, right.value_type)
    test.assertEqual(len(left.alternatives), len(right.alternatives))
    for a, b in zip(left.alternatives, right.alternatives):
        _same_violation(test, a, b)


class ExportsTestCase(TestCase):
    def test_package_exports_the_error_types(self):
        self.assertIn("Violation", validation.__all__)
        self.assertIn("ValidationError", validation.__all__)
        self.assertIs(validation.Violation, validation.errors.Violation)
        self.assertIs(
            validation.ValidationError, validation.errors.ValidationError
        )

    def test_errors_module_lists_both_in_all(self):
        self.assertIn("Violation", validation.errors.__all__)
        self.assertIn("ValidationError", validation.errors.__all__)


class ViolationTestCase(TestCase):
    def test_defaults(self):
        v = Violation(rule="r", message="m")
        self.assertEqual(v.rule, "r")
        self.assertEqual(v.message, "m")
        self.assertEqual(v.path, ())
        self.assertEqual(v.value_type, "")
        self.assertEqual(v.alternatives, ())

    def test_fields_are_keyword_only(self):
        with self.assertRaises(TypeError):
            Violation("r", "m")  # type: ignore[misc]  # kw_only by design

    def test_has_no_instance_dict(self):
        v = Violation(rule="r", message="m")
        self.assertFalse(hasattr(v, "__dict__"))

    def test_equality_is_identity(self):
        a = Violation(rule="r", message="m")
        b = Violation(rule="r", message="m")
        self.assertNotEqual(a, b)
        self.assertEqual(a, a)


class ValidationErrorTestCase(TestCase):
    def test_is_a_value_error_holding_the_violation(self):
        violation = Violation(rule="r", message="m")
        err = ValidationError(violation)
        self.assertIsInstance(err, ValueError)
        self.assertIs(err.violation, violation)
        self.assertEqual(err.args, (violation,))

    def test_prefix_prepends_to_the_path_in_place(self):
        violation = Violation(rule="r", message="m", path=("b",))
        err = ValidationError(violation)
        err.prefix("a")
        self.assertIs(err.violation, violation)
        self.assertEqual(err.violation.path, ("a", "b"))
        err.prefix(0)
        self.assertEqual(err.violation.path, (0, "a", "b"))

    def test_str_shows_path_message_and_rule(self):
        err = ValidationError(
            Violation(rule="size", message="Bad size", path=("user", 2))
        )
        self.assertEqual(str(err), "user.2: Bad size [size]")

    def test_str_without_path_keeps_message_and_rule(self):
        err = ValidationError(Violation(rule="size", message="Bad size"))
        self.assertEqual(str(err), "Bad size [size]")

    def test_pickle_roundtrip_keeps_every_field(self):
        v = DictValidator(
            a=ListValidator(vp.int_type_validator | vp.str_type_validator)
        )
        with self.assertRaises(ValidationError) as err_cm:
            v({"a": [1, "x", 2.5]})
        original = err_cm.exception

        restored = pickle.loads(pickle.dumps(original))

        self.assertIsInstance(restored, ValidationError)
        self.assertEqual(restored.violation.path, ("a", 2))
        self.assertEqual(len(restored.violation.alternatives), 2)
        _same_violation(self, original.violation, restored.violation)
        self.assertEqual(str(original), str(restored))


class LeafRulesTestCase(TestCase):
    def test_each_leaf_reports_its_default_rule(self):
        cases: list[tuple[str, t.Callable[[t.Any], None], t.Any]] = [
            ("none", NoneValidator(), 1),
            ("type", TypesValidator(int), "x"),
            ("values", ValuesSetValidator("a", "b"), "c"),
            ("size", SizeValidator(size=2), "abc"),
            ("size_range", SizeRangeValidator(min=1, max=2), "abc"),
            ("range", NumericValidator(min=1, max=5), 7.5),
            ("regex", StringRegexValidator(r"^[a-z]+$"), "ABC"),
        ]
        for rule, validator, value in cases:
            with self.subTest(rule=rule):
                with self.assertRaises(ValidationError) as err_cm:
                    validator(value)
                err = err_cm.exception
                self.assertIsInstance(err, ValueError)
                self.assertEqual(err.violation.rule, rule)
                self.assertEqual(err.violation.path, ())
                self.assertEqual(err.violation.value_type, type(value).__name__)
                self.assertTrue(err.violation.message)
                self.assertEqual(err.violation.alternatives, ())

    def test_name_property_is_the_default_rule(self):
        self.assertEqual(NoneValidator().name, "none")
        self.assertEqual(TypesValidator(int).name, "type")
        self.assertEqual(SizeRangeValidator(max=1).name, "size_range")
        self.assertEqual(NumericValidator(min=1).name, "range")

    def test_default_rule_is_snake_case_of_the_class_without_suffix(self):
        self.assertEqual(FailingValidator().name, "failing")
        self.assertEqual(_raise(FailingValidator(), 1).rule, "failing")
        self.assertEqual(ListValidator(vp.int_type_validator).name, "list")
        self.assertEqual(
            DictValueValidator(a=vp.int_type_validator).name, "dict_value"
        )
        self.assertEqual(
            CollectionItemsValidator(vp.int_type_validator).name,
            "collection_items",
        )

    def test_an_explicit_rule_name_of_a_class_is_kept(self):
        self.assertEqual(CustomRuleValidator().name, "custom")
        self.assertEqual(_raise(CustomRuleValidator(), 1).rule, "custom")

    def test_fail_helper_raises_with_the_rule_and_value_type(self):
        violation = _raise(FailingValidator(), 1.5)
        self.assertEqual(violation.message, "always fails")
        self.assertEqual(violation.value_type, "float")
        self.assertEqual(violation.path, ())

    def test_runtime_error_of_a_final_validator_is_unchanged(self):
        v = TypesValidator(int)
        v.set_final()
        with self.assertRaises(RuntimeError):
            v.conjoin(TypesValidator(str))
        with self.assertRaises(RuntimeError):
            v.disjoin(TypesValidator(str))
        with self.assertRaises(RuntimeError):
            v.invert()
        with self.assertRaises(RuntimeError):
            vp.none_validator.invert()


class NoValueLeakTestCase(TestCase):
    def _assert_no_secret(self, err: ValidationError, secret: str) -> None:
        self.assertNotIn(secret, str(err))
        self.assertNotIn(secret, repr(err))
        self.assertNotIn(secret, repr(err.args))
        self.assertNotIn(secret, repr(err.violation))
        self.assertNotIn(secret, err.violation.message)
        self.assertNotIn(secret, str(err.violation.path))

    def test_leaf_errors_do_not_hold_the_value(self):
        cases: list[tuple[t.Callable[[t.Any], None], t.Any]] = [
            (NoneValidator(), SECRET),
            (TypesValidator(int), SECRET),
            (ValuesSetValidator("a", "b"), SECRET),
            (SizeValidator(size=2), SECRET),
            (SizeRangeValidator(min=1, max=2), SECRET),
            (StringRegexValidator(r"^[0-9]+$"), SECRET),
            (~TypesValidator(str), SECRET),
        ]
        for validator, value in cases:
            with self.subTest(validator=repr(validator)):
                with self.assertRaises(ValidationError) as err_cm:
                    validator(value)
                self._assert_no_secret(err_cm.exception, SECRET)

    def test_numeric_error_does_not_hold_the_value(self):
        with self.assertRaises(ValidationError) as err_cm:
            NumericValidator(min=1, max=5)(987654321)
        self._assert_no_secret(err_cm.exception, "987654321")

    def test_nested_and_any_of_errors_do_not_hold_the_value(self):
        v = DictValidator(
            password=vp.int_type_validator | vp.none_validator.clone()
        )
        with self.assertRaises(ValidationError) as err_cm:
            v({"password": SECRET})
        err = err_cm.exception
        self._assert_no_secret(err, SECRET)
        for alt in err.violation.alternatives:
            self.assertNotIn(SECRET, repr(alt))


class NamedTestCase(TestCase):
    def test_named_returns_a_clone_with_the_new_rule(self):
        v = SizeValidator(size=2)
        nv = v.named("length")

        self.assertIsNot(nv, v)
        self.assertEqual(nv.name, "length")
        self.assertEqual(_raise(nv, "abc").rule, "length")

    def test_named_keeps_the_default_name_of_the_original(self):
        v = SizeValidator(size=2)
        v.named("length")

        self.assertEqual(v.name, "size")
        self.assertEqual(_raise(v, "abc").rule, "size")

    def test_named_works_on_a_final_validator(self):
        nv = vp.none_validator.named("nothing")

        self.assertEqual(_raise(nv, 1).rule, "nothing")
        self.assertEqual(_raise(vp.none_validator, 1).rule, "none")
        nv.conjoin(vp.none_validator)  # the clone is not final

    def test_named_validator_inverted_uses_the_new_name(self):
        iv = ~SizeValidator(size=2).named("length")
        self.assertEqual(_raise(iv, "ab").rule, "not_length")

    def test_name_covers_the_own_check_and_not_the_added_members(self):
        # `&` clones the type validator, so its own check stays in the clone
        # and takes the name; the added member keeps its own.
        v = vp.str_type_validator & SizeValidator(size=2)
        nv = v.named("login")
        self.assertEqual(_raise(nv, "abc").rule, "size")
        self.assertEqual(_raise(nv, 1).rule, "login")

    def test_the_order_of_naming_and_inversion_does_not_matter(self):
        a = ~SizeValidator(size=2).named("length")
        b = (~SizeValidator(size=2)).named("length")
        self.assertEqual(_raise(a, "ab").rule, "not_length")
        self.assertEqual(_raise(b, "ab").rule, "not_length")

    def test_naming_before_disjoining_names_the_all_failed_error(self):
        v = vp.int_type_validator.named("first") | vp.str_type_validator
        violation = _raise(v, 1.5)
        self.assertEqual(violation.rule, "first")
        self.assertEqual(
            [a.rule for a in violation.alternatives], ["first", "type"]
        )

    def test_naming_after_disjoining_names_the_all_failed_error(self):
        v = (vp.int_type_validator | vp.str_type_validator).named("either")
        violation = _raise(v, 1.5)
        self.assertEqual(violation.rule, "either")
        self.assertEqual(
            [a.rule for a in violation.alternatives], ["either", "type"]
        )

    def test_name_is_the_rule_of_a_failure_of_a_leaf(self):
        for v in (SizeValidator(size=2), SizeValidator(size=2).named("len")):
            with self.subTest(name=v.name):
                self.assertEqual(_raise(v, "abc").rule, v.name)

    def test_name_of_an_inverted_validator_is_the_inner_name(self):
        for inner, name in (
            (SizeValidator(size=2), "size"),
            (SizeValidator(size=2).named("len"), "len"),
        ):
            with self.subTest(name=name):
                iv = ~inner
                self.assertEqual(iv.name, name)
                self.assertEqual(_raise(iv, "ab").rule, f"not_{iv.name}")

    def test_name_of_a_named_disjunction_is_its_failure_rule(self):
        v = (vp.int_type_validator | vp.str_type_validator).named("either")
        self.assertEqual(v.name, "either")
        self.assertEqual(_raise(v, 1.5).rule, v.name)


class InvertedTestCase(TestCase):
    def test_inverted_failure_has_the_not_rule_and_message(self):
        violation = _raise(~TypesValidator(int), 1)
        self.assertEqual(violation.rule, "not_type")
        self.assertEqual(violation.message, "Inverted validator")
        self.assertEqual(violation.value_type, "int")
        self.assertEqual(violation.path, ())

    def test_inverted_valid_value_passes(self):
        (~TypesValidator(int))("x")


class PathTestCase(TestCase):
    def test_dict_path_is_the_key(self):
        v = DictValidator(a=vp.int_type_validator, b=vp.str_type_validator)
        violation = _raise(v, {"a": 1, "b": 2})
        self.assertEqual(violation.rule, "type")
        self.assertEqual(violation.path, ("b",))
        self.assertEqual(violation.value_type, "int")

    def test_list_path_is_the_index(self):
        v = ListValidator(vp.int_type_validator)
        self.assertEqual(_raise(v, [1, 2, "x"]).path, (2,))

    def test_tuple_path_is_the_index(self):
        v = TupleValidator(vp.int_type_validator, vp.str_type_validator)
        self.assertEqual(_raise(v, (1, 2)).path, (1,))

    def test_set_path_is_the_enumeration_index(self):
        # a set has no stable index: CollectionItemsValidator enumerates
        # the items in iteration order, so a single item is index 0
        v = SetValidator(vp.int_type_validator)
        violation = _raise(v, {"x"})
        self.assertEqual(violation.rule, "type")
        self.assertEqual(violation.path, (0,))

    def test_map_path_is_the_key_for_a_bad_value(self):
        v = MapValidator(vp.str_type_validator, vp.int_type_validator)
        violation = _raise(v, {"a": 1, "b": "x"})
        self.assertEqual(violation.path, ("b",))
        self.assertEqual(violation.value_type, "str")

    def test_map_path_marks_a_bad_key(self):
        v = MapValidator(vp.str_type_validator, vp.int_type_validator)
        violation = _raise(v, {"a": 1, 2: 3})
        self.assertEqual(violation.path, (2, "<key>"))
        self.assertEqual(violation.value_type, "int")

    def test_deep_path_is_outermost_first(self):
        v = DictValidator(
            a=ListValidator(DictValidator(b=vp.int_type_validator))
        )
        violation = _raise(v, {"a": [{"b": 1}, {"b": 2}, {"b": "x"}]})
        self.assertEqual(violation.path, ("a", 2, "b"))
        self.assertEqual(violation.rule, "type")

    def test_error_of_the_structure_itself_has_no_path(self):
        v = ListValidator(vp.int_type_validator, SizeValidator(size=3))
        violation = _raise(v, [1, 2])
        self.assertEqual(violation.rule, "size")
        self.assertEqual(violation.path, ())
        self.assertEqual(_raise(v, "not-list").path, ())

    def test_path_is_set_on_the_same_error_object(self):
        inner = ValidationError(Violation(rule="r", message="m"))

        def fn(value: t.Any) -> None:
            raise inner

        v = ListValidator(fn)
        with self.assertRaises(ValidationError) as err_cm:
            v([1])
        self.assertIs(err_cm.exception, inner)
        self.assertEqual(inner.violation.path, (0,))


class AnyOfTestCase(TestCase):
    def test_all_variants_failing_gives_one_any_of_error(self):
        v = vp.int_type_validator | vp.str_type_validator
        violation = _raise(v, 1.5)
        self.assertEqual(violation.rule, "any_of")
        self.assertEqual(violation.value_type, "float")
        self.assertEqual(violation.path, ())
        self.assertEqual(len(violation.alternatives), 2)
        for alt in violation.alternatives:
            self.assertEqual(alt.rule, "type")
            self.assertEqual(alt.value_type, "float")

    def test_alternatives_keep_the_order_of_the_variants(self):
        v = (
            SizeValidator(size=1)
            | TypesValidator(int)
            | StringRegexValidator(r"^[0-9]+$")
        )
        violation = _raise(v, "abc")
        self.assertEqual(
            [a.rule for a in violation.alternatives],
            ["size", "type", "regex"],
        )

    def test_the_own_name_replaces_any_of(self):
        v = (vp.int_type_validator | vp.str_type_validator).named("either")
        violation = _raise(v, 1.5)
        self.assertEqual(violation.rule, "either")
        self.assertEqual(len(violation.alternatives), 2)

    def test_a_passing_variant_means_no_error(self):
        v = vp.int_type_validator | vp.str_type_validator
        v(1)
        v("a")

    def test_any_of_inside_a_structure_has_the_path(self):
        v = DictValidator(a=vp.int_type_validator | vp.none_validator.clone())
        violation = _raise(v, {"a": "x"})
        self.assertEqual(violation.rule, "any_of")
        self.assertEqual(violation.path, ("a",))
        self.assertEqual(
            [a.rule for a in violation.alternatives], ["type", "none"]
        )

    def test_leaf_alternatives_have_no_alternatives(self):
        v = vp.int_type_validator | vp.str_type_validator
        for alt in _raise(v, 1.5).alternatives:
            self.assertEqual(alt.alternatives, ())


class UserFunctionTestCase(TestCase):
    def test_plain_value_error_becomes_a_violation(self):
        v = vp.int_type_validator & raising_plain
        with self.assertRaises(ValidationError) as err_cm:
            v(1)
        err = err_cm.exception
        self.assertEqual(err.violation.rule, "raising_plain")
        self.assertEqual(err.violation.message, "plain failure")
        self.assertEqual(err.violation.path, ())

    def test_the_original_error_is_the_cause(self):
        v = vp.int_type_validator & raising_plain
        with self.assertRaises(ValidationError) as err_cm:
            v(1)
        cause = err_cm.exception.__cause__
        self.assertIsInstance(cause, ValueError)
        self.assertNotIsInstance(cause, ValidationError)
        self.assertEqual(cause.args[0], "plain failure")  # type: ignore[union-attr]  # noqa: E501

    def test_no_args_gives_an_empty_message(self):
        v = vp.int_type_validator & raising_plain_no_args
        violation = _raise(v, 1)
        self.assertEqual(violation.rule, "raising_plain_no_args")
        self.assertEqual(violation.message, "")

    def test_a_validation_error_of_a_function_passes_unchanged(self):
        original = ValidationError(Violation(rule="mine", message="custom"))

        def fn(value: t.Any) -> None:
            raise original

        v = vp.int_type_validator & fn
        with self.assertRaises(ValidationError) as err_cm:
            v(1)
        self.assertIs(err_cm.exception, original)
        self.assertEqual(original.violation.rule, "mine")
        self.assertEqual(original.violation.message, "custom")

    def test_function_error_in_a_structure_has_the_path(self):
        v = DictValidator(a=vp.int_type_validator & raising_plain)
        violation = _raise(v, {"a": 1})
        self.assertEqual(violation.rule, "raising_plain")
        self.assertEqual(violation.path, ("a",))


class BareFunctionItemTestCase(TestCase):
    def _check(self, violation: Violation, path: tuple[t.Any, ...], vt: str):
        self.assertEqual(violation.rule, "raising_plain")
        self.assertEqual(violation.message, "plain failure")
        self.assertEqual(violation.path, path)
        self.assertEqual(violation.value_type, vt)

    def _error(self, validator: t.Callable[[t.Any], None], value: t.Any):
        with self.assertRaises(ValidationError) as err_cm:
            validator(value)
        cause = err_cm.exception.__cause__
        self.assertIsInstance(cause, ValueError)
        self.assertNotIsInstance(cause, ValidationError)
        self.assertEqual(cause.args[0], "plain failure")  # type: ignore[union-attr]  # noqa: E501
        return err_cm.exception.violation

    def test_list_item_function(self):
        violation = self._error(ListValidator(raising_plain), [1.5])
        self._check(violation, (0,), "float")

    def test_set_item_function(self):
        violation = self._error(SetValidator(raising_plain), {2})
        self._check(violation, (0,), "int")

    def test_tuple_item_function(self):
        violation = self._error(TupleValidator(raising_plain), ("x",))
        self._check(violation, (0,), "str")

    def test_dict_field_function(self):
        violation = self._error(DictValidator(a=raising_plain), {"a": 1.5})
        self._check(violation, ("a",), "float")

    def test_map_value_function(self):
        v = MapValidator(vp.str_type_validator, raising_plain)
        violation = self._error(v, {"k": 1.5})
        self._check(violation, ("k",), "float")

    def test_map_key_function(self):
        v = MapValidator(raising_plain, vp.int_type_validator)
        violation = self._error(v, {"k": 1})
        self._check(violation, ("k", "<key>"), "str")


class PlainValueErrorInValidateTestCase(TestCase):
    def test_plain_value_error_gets_the_default_rule_name(self):
        violation = _raise(PlainRaisingValidator(), SECRET)
        self.assertEqual(violation.rule, "plain_raising")
        self.assertEqual(violation.message, "m")
        self.assertEqual(violation.value_type, "str")

    def test_plain_value_error_gets_the_given_name(self):
        violation = _raise(PlainRaisingValidator().named("mine"), SECRET)
        self.assertEqual(violation.rule, "mine")
        self.assertEqual(violation.message, "m")

    def test_the_value_of_a_plain_value_error_does_not_leak(self):
        with self.assertRaises(ValidationError) as err_cm:
            PlainRaisingValidator()(SECRET)
        err = err_cm.exception
        self.assertNotIn(SECRET, str(err))
        self.assertNotIn(SECRET, repr(err))
        self.assertNotIn(SECRET, repr(err.args))
        self.assertNotIn(SECRET, repr(err.violation))
