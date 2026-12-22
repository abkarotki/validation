import typing as t
from unittest import TestCase

from validation import (
    AnyOfValidator,
    DictValidator,
    ListValidator,
    MapValidator,
    NotValidator,
    SizeValidator,
    TupleValidator,
    TypesValidator,
)
from validation.contrib.reports.builder import ReportBuilder, type_name
from validation.errors import UNKNOWN


class RecordingBuilder(ReportBuilder[list[t.Any]]):
    """Reports a failure as the list of the hooks it called, outermost last."""

    def leaf(self, validator, err):
        return [("leaf", type(validator).__name__)]

    def inverted(self, validator, err):
        return [("inverted", type(validator).__name__)]

    def any_of(self, validator, err, alternatives):
        return [("any_of", alternatives)]

    def item(self, key, inner):
        return [*inner, ("item", key)]

    def map_key(self, key, inner):
        return [*inner, ("map_key", key)]

    def foreign(self, source, err, value):
        return [("foreign", source, value)]


def error_of(validator: t.Any, value: t.Any) -> ValueError:
    try:
        validator(value)
    except ValueError as err:
        return err
    raise AssertionError("the value passed")


class HooksTestCase(TestCase):
    def test_a_leaf(self):
        err = error_of(SizeValidator(1), "ab")
        self.assertEqual(
            RecordingBuilder().visit(err), [("leaf", "SizeValidator")]
        )

    def test_an_inverted_validator(self):
        err = error_of(~TypesValidator(int), 1)
        self.assertEqual(
            RecordingBuilder().visit(err), [("inverted", "NotValidator")]
        )

    def test_the_alternatives_come_in_the_order_of_the_members(self):
        v = AnyOfValidator(TypesValidator(int), SizeValidator(1))
        report = RecordingBuilder().visit(error_of(v, "ab"))
        self.assertEqual(
            report,
            [
                (
                    "any_of",
                    [
                        [("leaf", "TypesValidator")],
                        [("leaf", "SizeValidator")],
                    ],
                )
            ],
        )

    def test_the_keys_of_nested_items_are_wrapped_from_the_inside_out(self):
        v = DictValidator(a=ListValidator(TupleValidator(SizeValidator(1))))
        report = RecordingBuilder().visit(error_of(v, {"a": [("x",), ("yy",)]}))
        self.assertEqual(
            report,
            [
                ("leaf", "SizeValidator"),
                ("item", 0),
                ("item", 1),
                ("item", "a"),
            ],
        )

    def test_a_map_key_and_a_map_value(self):
        v = MapValidator(SizeValidator(1), TypesValidator(int))
        self.assertEqual(
            RecordingBuilder().visit(error_of(v, {"ab": 1})),
            [("leaf", "SizeValidator"), ("map_key", "ab")],
        )
        self.assertEqual(
            RecordingBuilder().visit(error_of(v, {"a": "x"})),
            [("leaf", "TypesValidator"), ("item", "a")],
        )

    def test_a_missing_key_is_a_leaf_of_the_dict_under_its_key(self):
        report = RecordingBuilder().visit(
            error_of(DictValidator(a=TypesValidator(int)), {})
        )
        self.assertEqual(
            report, [("leaf", "DictValueValidator"), ("item", "a")]
        )

    def test_a_foreign_error_gets_the_source_and_the_value(self):
        err = ValueError("odd")
        self.assertEqual(
            RecordingBuilder().visit(err, "src", 5), [("foreign", "src", 5)]
        )
        self.assertEqual(
            RecordingBuilder().visit(err), [("foreign", None, UNKNOWN)]
        )


class LeafOverridingBuilder(RecordingBuilder):
    def visit_leaf(self, validator, err):
        return [("visit_leaf", type(validator).__name__)]


class MissingKeyGoesThroughVisitLeafTestCase(TestCase):
    def test_a_subclass_overriding_visit_leaf_sees_a_missing_key(self):
        report = LeafOverridingBuilder().visit(
            error_of(DictValidator(a=TypesValidator(int)), {})
        )
        self.assertEqual(
            report, [("visit_leaf", "DictValueValidator"), ("item", "a")]
        )


def odd(value: t.Any) -> None:
    raise ValueError("odd")


class ChildrenGetTheirSourceAndValueTestCase(TestCase):
    def test_a_foreign_error_of_a_child_gets_its_function_and_item(self):
        cases: dict[str, tuple[t.Any, t.Any, list[t.Any]]] = {
            "tuple": (
                TupleValidator(odd),
                (5,),
                [("foreign", odd, 5), ("item", 0)],
            ),
            "list": (
                ListValidator(odd),
                [5],
                [("foreign", odd, 5), ("item", 0)],
            ),
            "dict": (
                DictValidator(a=odd),
                {"a": 5},
                [("foreign", odd, 5), ("item", "a")],
            ),
            "map value": (
                MapValidator(TypesValidator(str), odd),
                {"k": 5},
                [("foreign", odd, 5), ("item", "k")],
            ),
            "map key": (
                MapValidator(odd, TypesValidator(int)),
                {"k": 5},
                [("foreign", odd, "k"), ("map_key", "k")],
            ),
            "any_of": (
                AnyOfValidator(odd),
                5,
                [("any_of", [[("foreign", odd, 5)]])],
            ),
        }
        for name, (validator, value, expected) in cases.items():
            with self.subTest(parent=name):
                report = RecordingBuilder().visit(error_of(validator, value))
                self.assertEqual(report, expected)


class DefaultHooksTestCase(TestCase):
    def test_a_hook_not_implemented_raises(self):
        builder = ReportBuilder[t.Any]()
        v = SizeValidator(1)
        err = error_of(v, "ab")
        calls: dict[str, t.Callable[[], t.Any]] = {
            "leaf": lambda: builder.leaf(v, err),
            "inverted": lambda: builder.inverted(NotValidator(v), err),
            "any_of": lambda: builder.any_of(AnyOfValidator(v), err, []),
            "item": lambda: builder.item(0, None),
            "map_key": lambda: builder.map_key(0, None),
            "foreign": lambda: builder.foreign(None, err, UNKNOWN),
        }
        for name, call in calls.items():
            with self.subTest(hook=name):
                with self.assertRaises(NotImplementedError):
                    call()


class TypeNameTestCase(TestCase):
    def test_the_name_of_the_type_or_empty_when_unknown(self):
        self.assertEqual(type_name(1), "int")
        self.assertEqual(type_name(UNKNOWN), "")
