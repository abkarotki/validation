import functools
import pickle
import typing as t
from unittest import TestCase

import validation.presets as vp
from validation import (
    BaseValueValidator,
    DictValidator,
    ListValidator,
    MapValidator,
    NumericValidator,
    SetValidator,
    SizeRangeValidator,
    SizeValidator,
    StringRegexValidator,
    TupleValidator,
    TypesValidator,
    ValuesSetValidator,
)
from validation.contrib.reports import Violation, ViolationBuilder
from validation.contrib.reports.interfaces import ErrorVisitor

SECRET = "s3cr3t-p4ssw0rd"


class HelloWorldValidator(BaseValueValidator):
    def validate(self, value: t.Any) -> None:
        raise ValueError(self.ERR_CODE, self, value)


class DescribedValidator(BaseValueValidator):
    def validate(self, value: t.Any) -> None:
        raise ValueError(self.ERR_CODE, self, value, 7)

    def describe(self, err: ValueError) -> str:
        return f"Seven is expected, got {err.args[3]}"


class MyError(ValueError):
    pass


class RaisingOwnErrorValidator(BaseValueValidator):
    def validate(self, value: t.Any) -> None:
        raise MyError("boom")


def check_even(value: t.Any) -> None:
    if value % 2:
        raise ValueError("odd")


def raising_no_args(value: t.Any) -> None:
    raise ValueError()


def raising_own(value: t.Any) -> None:
    raise MyError("custom")


def reject(value: t.Any) -> None:
    raise ValueError("nope")


def violation_of(validator: t.Any, value: t.Any) -> Violation:
    try:
        validator(value)
    except ValueError as err:
        return ViolationBuilder().visit(err, source=validator)
    raise AssertionError("ValueError was not raised")


def as_tuple(violation: Violation) -> tuple[t.Any, ...]:
    return (
        violation.code,
        violation.rule,
        violation.message,
        violation.path,
        violation.value_type,
        tuple(as_tuple(a) for a in violation.alternatives),
    )


def texts(violation: Violation) -> list[str]:
    result = [repr(violation)]
    for alt in violation.alternatives:
        result.extend(texts(alt))
    return result


class ViolationTestCase(TestCase):
    def test_defaults(self):
        v = Violation(code="C", rule="r", message="m")

        self.assertEqual(v.path, ())
        self.assertEqual(v.value_type, "")
        self.assertEqual(v.alternatives, ())

    def test_fields_are_keyword_only(self):
        with self.assertRaises(TypeError):
            Violation("C", "r", "m")  # type: ignore[misc]

    def test_has_no_instance_dict(self):
        v = Violation(code="C", rule="r", message="m")
        self.assertFalse(hasattr(v, "__dict__"))

    def test_equality_is_identity(self):
        a = Violation(code="C", rule="r", message="m")
        b = Violation(code="C", rule="r", message="m")
        self.assertNotEqual(a, b)
        self.assertEqual(a, a)

    def test_pickle_roundtrip_keeps_every_field(self):
        v = DictValidator(
            a=TypesValidator(str) | check_even,
            b=ListValidator(NumericValidator(min=1)),
        )
        violation = violation_of(v, {"a": 3, "b": [2]})
        violation_b = violation_of(v, {"a": "x", "b": [0]})

        for original in (violation, violation_b):
            with self.subTest(code=original.code):
                restored = pickle.loads(pickle.dumps(original))
                self.assertIsInstance(restored, Violation)
                self.assertEqual(as_tuple(restored), as_tuple(original))
        self.assertTrue(violation.alternatives)


class ViolationBuilderTestCase(TestCase):
    def test_is_an_error_visitor(self):
        self.assertIsInstance(ViolationBuilder(), ErrorVisitor)


class LeafViolationTestCase(TestCase):
    def test_every_leaf_has_code_rule_message_and_value_type(self):
        cases: list[tuple[t.Any, t.Any, str, str, str, str]] = [
            (
                vp.none_validator,
                True,
                "NONE",
                "none",
                "Value is not None",
                "bool",
            ),
            (
                TypesValidator(float, int),
                "1",
                "TYPE",
                "type",
                "Value type is not one of enabled",
                "str",
            ),
            (
                ValuesSetValidator("a", "b"),
                "wrong",
                "VALUES",
                "values",
                "Value is not one of enabled",
                "str",
            ),
            (
                SizeValidator(5),
                "123456",
                "SIZE",
                "size",
                "Invalid value size, expected 5",
                "str",
            ),
            (
                SizeRangeValidator(min=5, max=10),
                [1],
                "SIZE_RANGE",
                "size_range",
                "Value size is not in range 5..10",
                "list",
            ),
            (
                StringRegexValidator(r"^[a-z]{5}$"),
                "WRONG",
                "REGEX",
                "regex",
                "Value does not match with regex pattern '^[a-z]{5}$'",
                "str",
            ),
        ]
        for validator, value, code, rule, message, value_type in cases:
            with self.subTest(code=code):
                violation = violation_of(validator, value)
                self.assertEqual(violation.code, code)
                self.assertEqual(violation.rule, rule)
                self.assertEqual(violation.message, message)
                self.assertEqual(violation.value_type, value_type)
                self.assertEqual(violation.path, ())
                self.assertEqual(violation.alternatives, ())

    def test_numeric_message_marks_included_and_missing_ends(self):
        cases: list[tuple[NumericValidator[float], float, str]] = [
            (
                NumericValidator[float](
                    min=1.0, is_min_included=True, max=10.0
                ),
                10.0,
                "Value is not in range [1.0, 10.0)",
            ),
            (
                NumericValidator[float](
                    min=1.0, max=10.0, is_max_included=True
                ),
                1.0,
                "Value is not in range (1.0, 10.0]",
            ),
            (
                NumericValidator[float](max=10.0),
                10.0,
                "Value is not in range (-inf, 10.0)",
            ),
            (
                NumericValidator[float](min=10.0, is_min_included=True),
                9.0,
                "Value is not in range [10.0, inf)",
            ),
        ]
        for validator, value, message in cases:
            with self.subTest(message=message):
                violation = violation_of(validator, value)
                self.assertEqual(violation.code, "RANGE")
                self.assertEqual(violation.rule, "range")
                self.assertEqual(violation.message, message)
                self.assertEqual(violation.value_type, "float")

    def test_a_leaf_in_a_conjunction_has_its_own_rule(self):
        v = TypesValidator(str) & SizeValidator(3)

        violation = violation_of(v, "ab")

        self.assertEqual(violation.code, "SIZE")
        self.assertEqual(violation.rule, "size")

    def test_named_changes_the_rule_and_not_the_code(self):
        v = TypesValidator(int).named("number")

        violation = violation_of(v, "x")

        self.assertEqual(violation.code, "TYPE")
        self.assertEqual(violation.rule, "number")


class InvertedViolationTestCase(TestCase):
    def test_an_inverted_validator_reports_the_not_rule(self):
        iv = ~TypesValidator(int)

        violation = violation_of(iv, 1)

        self.assertEqual(violation.code, "INVERTED")
        self.assertEqual(violation.rule, "not_type")
        self.assertEqual(violation.message, "Inverted validator")
        self.assertEqual(violation.value_type, "int")
        self.assertEqual(violation.path, ())

    def test_named_before_or_after_the_inversion_gives_not_name(self):
        for iv in (
            ~TypesValidator(int).named("number"),
            (~TypesValidator(int)).named("number"),
        ):
            with self.subTest(iv=iv):
                self.assertEqual(violation_of(iv, 1).rule, "not_number")


class AnyOfViolationTestCase(TestCase):
    def test_an_unnamed_disjunction_has_the_rule_any_of(self):
        v = TypesValidator(int) | SizeValidator(1)

        violation = violation_of(v, "ab")

        self.assertEqual(violation.code, "ANY_OF")
        self.assertEqual(violation.rule, "any_of")
        self.assertEqual(
            [a.rule for a in violation.alternatives], ["type", "size"]
        )

    def test_a_named_disjunction_keeps_its_name(self):
        v = (TypesValidator(int) | SizeValidator(1)).named("opt")

        violation = violation_of(v, "ab")

        self.assertEqual(violation.rule, "opt")

    def test_an_unnamed_disjunction_in_a_structure_has_the_rule_any_of(self):
        v = DictValidator(a=TypesValidator(int) | SizeValidator(1))

        violation = violation_of(v, {"a": "xy"})

        self.assertEqual(violation.code, "ANY_OF")
        self.assertEqual(violation.rule, "any_of")
        self.assertEqual(violation.path, ("a",))

    def test_all_alternatives_failing_gives_one_violation_with_each(self):
        v = (TypesValidator(int) | SizeValidator(1) | reject).named("opt")

        violation = violation_of(v, "ab")

        self.assertEqual(violation.code, "ANY_OF")
        self.assertEqual(violation.rule, "opt")
        self.assertEqual(
            violation.message, "Value does not match any of the alternatives"
        )
        self.assertEqual(violation.value_type, "str")
        self.assertEqual(violation.path, ())
        self.assertEqual(len(violation.alternatives), 3)

    def test_alternatives_follow_the_order_of_the_variants(self):
        v = TypesValidator(int) | SizeValidator(1) | StringRegexValidator("z")

        violation = violation_of(v, "ab")

        self.assertEqual(
            [a.code for a in violation.alternatives],
            ["TYPE", "SIZE", "REGEX"],
        )
        self.assertEqual(
            [a.rule for a in violation.alternatives[1:]], ["size", "regex"]
        )
        for alt in violation.alternatives:
            self.assertEqual(alt.value_type, "str")
            self.assertEqual(alt.alternatives, ())

    def test_a_function_alternative_is_foreign_and_named_by_the_function(self):
        v = TypesValidator(str) | check_even

        violation = violation_of(v, 3)

        alt = violation.alternatives[1]
        self.assertEqual(alt.code, "FOREIGN")
        self.assertEqual(alt.rule, "check_even")
        self.assertEqual(alt.message, "odd")
        self.assertEqual(alt.value_type, "int")

    def test_any_of_inside_a_structure_has_the_path(self):
        v = DictValidator(
            a=ListValidator(TypesValidator(int) | SizeValidator(1))
        )

        violation = violation_of(v, {"a": [1, "xy"]})

        self.assertEqual(violation.code, "ANY_OF")
        self.assertEqual(violation.path, ("a", 1))
        for alt in violation.alternatives:
            self.assertEqual(alt.path, ())

    def test_a_passing_alternative_means_no_error(self):
        v = TypesValidator(int) | SizeValidator(1)
        v("x")


class PathTestCase(TestCase):
    def setUp(self) -> None:
        self.user = DictValidator(
            login=TypesValidator(str) & SizeRangeValidator(max=8, min=3),
            tags=ListValidator(StringRegexValidator(r"^[a-z]+$")),
            pair=TupleValidator(
                NumericValidator(min=0, is_min_included=True),
                TypesValidator(str),
            ),
            meta=MapValidator(TypesValidator(str), NumericValidator(max=10)),
        )
        self.ok: dict[str, t.Any] = dict(
            login="alice", tags=["a", "b"], pair=(1, "x"), meta={"k": 1}
        )

    def test_the_valid_value_passes(self):
        self.user(self.ok)

    def test_a_dict_item_gives_the_key(self):
        violation = violation_of(self.user, {**self.ok, "login": "al"})
        self.assertEqual(violation.path, ("login",))
        self.assertEqual(violation.code, "SIZE_RANGE")

    def test_a_list_item_gives_the_index_under_the_key(self):
        violation = violation_of(self.user, {**self.ok, "tags": ["a", "B"]})
        self.assertEqual(violation.path, ("tags", 1))
        self.assertEqual(violation.code, "REGEX")
        self.assertEqual(violation.value_type, "str")

    def test_a_tuple_item_gives_the_index_under_the_key(self):
        violation = violation_of(self.user, {**self.ok, "pair": (-1, "x")})
        self.assertEqual(violation.path, ("pair", 0))
        self.assertEqual(violation.code, "RANGE")
        self.assertEqual(violation.value_type, "int")

    def test_a_map_value_gives_its_key(self):
        violation = violation_of(self.user, {**self.ok, "meta": {"k": 99}})
        self.assertEqual(violation.path, ("meta", "k"))
        self.assertEqual(violation.code, "RANGE")

    def test_a_map_key_gives_the_key_and_the_marker(self):
        violation = violation_of(self.user, {**self.ok, "meta": {1: 1}})
        self.assertEqual(violation.path, ("meta", 1, "<key>"))
        self.assertEqual(violation.code, "TYPE")
        self.assertEqual(violation.value_type, "int")

    def test_a_set_item_gives_the_enumeration_index(self):
        v = SetValidator(vp.int_type_validator)
        self.assertEqual(violation_of(v, {"x"}).path, (0,))

    def test_a_list_at_the_root(self):
        v = ListValidator(vp.int_type_validator)
        self.assertEqual(violation_of(v, [1, 2, "x"]).path, (2,))

    def test_a_failure_of_the_structure_itself_has_no_path(self):
        v = ListValidator(vp.int_type_validator, SizeValidator(2))
        violation = violation_of(v, [1])
        self.assertEqual(violation.path, ())
        self.assertEqual(violation.code, "SIZE")

    def test_a_missing_key_is_reported_by_the_dict_validator(self):
        v = DictValidator(a=vp.int_type_validator)
        violation = violation_of(v, {})
        self.assertEqual(violation.path, ("a",))
        self.assertEqual(violation.code, "DICT_MISSING_KEY")
        self.assertEqual(violation.value_type, "dict")

    def test_nesting_accumulates_outermost_first(self):
        v = DictValidator(
            users=ListValidator(
                DictValidator(age=NumericValidator(min=0, is_min_included=True))
            )
        )

        violation = violation_of(v, {"users": [{"age": 1}, {"age": -1}]})

        self.assertEqual(violation.path, ("users", 1, "age"))
        self.assertEqual(violation.code, "RANGE")

    def test_an_inversion_in_an_item_has_the_path(self):
        v = DictValidator(a=~TypesValidator(int))

        violation = violation_of(v, {"a": 1})

        self.assertEqual(violation.path, ("a",))
        self.assertEqual(violation.rule, "not_type")


class ForeignViolationTestCase(TestCase):
    def test_a_function_error_in_a_dict_is_named_by_the_function(self):
        v = DictValidator(a=check_even)

        violation = violation_of(v, {"a": 3})

        self.assertEqual(violation.code, "FOREIGN")
        self.assertEqual(violation.rule, "check_even")
        self.assertEqual(violation.message, "odd")
        self.assertEqual(violation.path, ("a",))
        self.assertEqual(violation.value_type, "int")
        self.assertEqual(violation.alternatives, ())

    def test_a_function_error_in_a_list_tuple_and_map(self):
        cases: list[tuple[t.Any, t.Any, tuple[t.Any, ...]]] = [
            (ListValidator(check_even), [2, 3], (1,)),
            (TupleValidator(check_even), (3,), (0,)),
            (MapValidator(TypesValidator(str), check_even), {"k": 3}, ("k",)),
            (
                MapValidator(check_even, TypesValidator(str)),
                {3: "v"},
                (3, "<key>"),
            ),
        ]
        for validator, value, path in cases:
            with self.subTest(path=path):
                violation = violation_of(validator, value)
                self.assertEqual(violation.code, "FOREIGN")
                self.assertEqual(violation.rule, "check_even")
                self.assertEqual(violation.message, "odd")
                self.assertEqual(violation.path, path)
                self.assertEqual(violation.value_type, "int")

    def test_an_error_without_args_has_an_empty_message(self):
        violation = violation_of(DictValidator(a=raising_no_args), {"a": 1})

        self.assertEqual(violation.code, "FOREIGN")
        self.assertEqual(violation.message, "")
        self.assertEqual(violation.rule, "raising_no_args")

    def test_an_own_subclass_of_value_error_is_foreign(self):
        violation = violation_of(DictValidator(a=raising_own), {"a": 1})

        self.assertEqual(violation.code, "FOREIGN")
        self.assertEqual(violation.message, "custom")
        self.assertEqual(violation.path, ("a",))

    def test_a_function_inside_a_conjunction_keeps_its_message(self):
        v = TypesValidator(int) & check_even

        violation = violation_of(v, 3)

        self.assertEqual(violation.code, "FOREIGN")
        self.assertEqual(violation.message, "odd")

    def test_a_function_in_a_conjunction_in_a_dict_is_named_by_the_validator(
        self,
    ):
        v = DictValidator(a=(TypesValidator(int) & check_even).named("num"))

        violation = violation_of(v, {"a": 3})

        self.assertEqual(violation.code, "FOREIGN")
        self.assertEqual(violation.rule, "num")
        self.assertEqual(violation.message, "odd")
        self.assertEqual(violation.path, ("a",))
        self.assertEqual(violation.value_type, "int")

    def test_a_callable_without_a_name_gets_the_unknown_rule(self):
        v = DictValidator(a=functools.partial(check_even))

        violation = violation_of(v, {"a": 3})

        self.assertEqual(violation.code, "FOREIGN")
        self.assertEqual(violation.rule, "unknown")

    def test_a_source_with_a_name_that_is_not_a_str_is_named_by_dunder_name(
        self,
    ):
        class Source:
            name = 5
            __name__ = "fn"

        violation = ViolationBuilder().visit_foreign(
            Source(), ValueError("x"), 1
        )

        self.assertEqual(violation.rule, "fn")

    def test_a_source_with_no_usable_name_is_unknown(self):
        class Source:
            name = None

        violation = ViolationBuilder().visit_foreign(
            Source(), ValueError("x"), 1
        )

        self.assertEqual(violation.rule, "unknown")

    def test_a_foreign_error_at_the_root_has_no_value_type(self):
        v = TypesValidator(int)

        violation = ViolationBuilder().visit(ValueError("odd"), source=v)

        self.assertEqual(violation.code, "FOREIGN")
        self.assertEqual(violation.rule, "type")
        self.assertEqual(violation.message, "odd")
        self.assertEqual(violation.value_type, "")
        self.assertEqual(violation.path, ())

    def test_odd_shapes_at_the_root_are_foreign(self):
        v = TypesValidator(int)
        errors = [
            ValueError(),
            ValueError("CODE", "not-a-validator", 1),
            ValueError(1, v, 2),
            ValueError("CODE", v),
            MyError("custom"),
        ]
        for err in errors:
            with self.subTest(args=err.args):
                violation = ViolationBuilder().visit(err, source=v)
                self.assertEqual(violation.code, "FOREIGN")
                self.assertEqual(violation.value_type, "")
                self.assertEqual(
                    violation.message, str(err.args[0]) if err.args else ""
                )


class CustomValidatorViolationTestCase(TestCase):
    def test_a_custom_leaf_is_explained_with_its_derived_code(self):
        violation = violation_of(HelloWorldValidator(), 5)

        self.assertEqual(violation.code, "HELLO_WORLD")
        self.assertEqual(violation.rule, "hello_world")
        self.assertEqual(violation.value_type, "int")

    def test_the_default_message_is_the_code(self):
        violation = violation_of(HelloWorldValidator(), 5)
        self.assertEqual(violation.message, "HELLO_WORLD")

    def test_an_overridden_describe_gives_the_message(self):
        violation = violation_of(DescribedValidator(), 5)

        self.assertEqual(violation.code, "DESCRIBED")
        self.assertEqual(violation.message, "Seven is expected, got 7")

    def test_a_custom_leaf_in_a_structure_has_the_path(self):
        v = DictValidator(a=ListValidator(HelloWorldValidator()))

        violation = violation_of(v, {"a": [1]})

        self.assertEqual(violation.code, "HELLO_WORLD")
        self.assertEqual(violation.path, ("a", 0))

    def test_a_custom_exception_of_a_validator_is_foreign(self):
        v = DictValidator(a=RaisingOwnErrorValidator())

        violation = violation_of(v, {"a": 1})

        self.assertEqual(violation.code, "FOREIGN")
        self.assertEqual(violation.rule, "raising_own_error")
        self.assertEqual(violation.message, "boom")
        self.assertEqual(violation.path, ("a",))


class NoValueLeakTestCase(TestCase):
    def test_no_violation_holds_the_checked_value(self):
        validators: list[tuple[str, t.Any, t.Any]] = [
            ("types", TypesValidator(int), SECRET),
            ("regex", StringRegexValidator(r"^\d+$"), SECRET),
            ("size", SizeValidator(1), SECRET),
            ("values", ValuesSetValidator("a"), SECRET),
            ("inverted", ~TypesValidator(str), SECRET),
            ("any_of", TypesValidator(int) | SizeValidator(1), SECRET),
            ("function", DictValidator(a=reject), {"a": SECRET}),
            ("list", ListValidator(TypesValidator(int)), [SECRET]),
            ("dict", DictValidator(a=TypesValidator(int)), {"a": SECRET}),
            (
                "map value",
                MapValidator(vp.str_type_validator, TypesValidator(int)),
                {"k": SECRET},
            ),
        ]
        for name, validator, value in validators:
            with self.subTest(name=name):
                violation = violation_of(validator, value)
                for text in texts(violation):
                    self.assertNotIn(SECRET, text)
