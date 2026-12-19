import importlib
import typing as t
from unittest import TestCase

import validation
import validation.base
import validation.errors
from validation import (
    BaseValueValidator,
    DictValidator,
    ErrorVisitor,
    ListValidator,
    MapValidator,
    SizeValidator,
    TupleValidator,
    TypesValidator,
)
from validation.base import explain_error
from validation.errors import UNKNOWN


class MyError(ValueError):
    pass


class HelloWorldValidator(BaseValueValidator):
    def validate(self, value: t.Any) -> None:
        raise ValueError(self.ERR_CODE, self, value)


class RaisingOwnErrorValidator(BaseValueValidator):
    def validate(self, value: t.Any) -> None:
        raise MyError("boom")


def reject(value: t.Any) -> None:
    raise ValueError("nope")


def reject_without_args(value: t.Any) -> None:
    raise ValueError()


def reject_with_own_error(value: t.Any) -> None:
    raise MyError("custom")


def name_of(source: t.Any) -> str:
    name = getattr(source, "name", None)
    return name if isinstance(name, str) else source.__name__


class RecordingVisitor(ErrorVisitor[str]):
    """Builds a string and records what it was given."""

    def __init__(self) -> None:
        self.calls: list[tuple[t.Any, ...]] = []

    def leaf(self, validator: t.Any, err: ValueError) -> str:
        self.calls.append(("leaf", validator, err))
        return f"leaf:{err.args[0]}"

    def inverted(self, validator: t.Any, err: ValueError) -> str:
        self.calls.append(("inverted", validator, err))
        return f"inverted:{err.args[0]}"

    def any_of(
        self, validator: t.Any, err: ValueError, alternatives: list[str]
    ) -> str:
        self.calls.append(("any_of", validator, err, alternatives))
        return "any_of[" + ",".join(alternatives) + "]"

    def item(self, validator: t.Any, key: t.Any, inner: str) -> str:
        self.calls.append(("item", validator, key, inner))
        return f"{key}>{inner}"

    def map_key(self, validator: t.Any, key: t.Any, inner: str) -> str:
        self.calls.append(("map_key", validator, key, inner))
        return f"key:{key}>{inner}"

    def foreign(self, source: t.Any, err: ValueError, value: t.Any) -> str:
        self.calls.append(("foreign", source, err, value))
        return f"foreign:{name_of(source)}:{value!r}"


def error_of(validator: t.Any, value: t.Any) -> ValueError:
    try:
        validator(value)
    except ValueError as err:
        return err
    raise AssertionError("ValueError was not raised")


def explain(validator: t.Any, value: t.Any) -> tuple[str, RecordingVisitor]:
    visitor = RecordingVisitor()
    return validator.explain(error_of(validator, value), visitor), visitor


class ModuleContentTestCase(TestCase):
    def test_validation_error_is_in_no_module(self):
        for name in (
            "validation",
            "validation.errors",
            "validation.base",
            "validation.common",
            "validation.structural",
            "validation.contrib.errors",
            "validation.contrib.errors.violation",
        ):
            with self.subTest(module=name):
                module = importlib.import_module(name)
                self.assertFalse(hasattr(module, "ValidationError"))

    def test_the_errors_module_lists_the_visitor_and_unknown(self):
        self.assertIn("ErrorVisitor", validation.errors.__all__)
        self.assertIn("UNKNOWN", validation.errors.__all__)
        self.assertNotIn("Violation", validation.errors.__all__)

    def test_unknown_is_a_marker_that_is_not_none(self):
        self.assertIsNotNone(UNKNOWN)
        self.assertIs(validation.errors.UNKNOWN, UNKNOWN)

    def test_the_visitor_is_exported_from_the_core_module(self):
        self.assertIs(validation.ErrorVisitor, validation.errors.ErrorVisitor)


class ErrorVisitorTestCase(TestCase):
    def test_it_is_generic_over_its_result(self):
        self.assertIsNotNone(ErrorVisitor[str])
        self.assertTrue(issubclass(RecordingVisitor, ErrorVisitor))

    def test_every_method_raises_not_implemented_by_default(self):
        v = TypesValidator(int)
        err = ValueError("TYPE", v, "x", (int,))
        visitor: ErrorVisitor[t.Any] = ErrorVisitor()
        calls: dict[str, t.Callable[[], t.Any]] = {
            "leaf": lambda: visitor.leaf(v, err),
            "inverted": lambda: visitor.inverted(v, err),
            "any_of": lambda: visitor.any_of(v, err, []),
            "item": lambda: visitor.item(v, 0, "inner"),
            "map_key": lambda: visitor.map_key(v, "k", "inner"),
            "foreign": lambda: visitor.foreign(v, err, "x"),
        }
        for name, call in calls.items():
            with self.subTest(method=name):
                with self.assertRaises(NotImplementedError):
                    call()

    def test_explain_with_a_visitor_that_lacks_a_method_raises(self):
        v = TypesValidator(int)

        with self.assertRaises(NotImplementedError):
            v.explain(error_of(v, "x"), ErrorVisitor())


class DecodedPartsTestCase(TestCase):
    def test_a_leaf_gets_its_validator_and_error(self):
        v = SizeValidator(2)
        err = error_of(v, "abc")
        visitor = RecordingVisitor()

        result = v.explain(err, visitor)

        self.assertEqual(result, "leaf:SIZE")
        self.assertEqual(visitor.calls, [("leaf", v, err)])

    def test_an_inverted_validator_gets_the_inverted_call(self):
        iv = ~SizeValidator(3)
        err = error_of(iv, "abc")
        visitor = RecordingVisitor()

        result = iv.explain(err, visitor)

        self.assertEqual(result, "inverted:INVERTED")
        self.assertEqual(visitor.calls, [("inverted", iv, err)])

    def test_any_of_gets_the_results_of_every_alternative_in_order(self):
        v = TypesValidator(int) | SizeValidator(1) | reject

        result, visitor = explain(v, "ab")

        self.assertEqual(
            result, "any_of[leaf:TYPE,leaf:SIZE,foreign:reject:'ab']"
        )
        any_of_call = visitor.calls[-1]
        self.assertEqual(any_of_call[0], "any_of")
        self.assertIs(any_of_call[1], v)
        self.assertEqual(any_of_call[2].args[:3], ("ANY_OF", v, "ab"))
        self.assertEqual(
            any_of_call[3], ["leaf:TYPE", "leaf:SIZE", "foreign:reject:'ab'"]
        )

    def test_an_item_gets_the_key_and_the_result_of_the_inner_explain(self):
        v = ListValidator(SizeValidator(1))

        result, visitor = explain(v, ["a", "bb"])

        self.assertEqual(result, "1>leaf:SIZE")
        item_call = visitor.calls[-1]
        self.assertEqual(item_call[0], "item")
        self.assertEqual(item_call[2:], (1, "leaf:SIZE"))

    def test_items_nest_with_the_inner_result_already_built(self):
        v = DictValidator(
            tags=ListValidator(TupleValidator(TypesValidator(int)))
        )

        result, visitor = explain(v, {"tags": [(1,), ("x",)]})

        self.assertEqual(result, "tags>1>0>leaf:TYPE")
        self.assertEqual(
            [c[0] for c in visitor.calls], ["leaf", "item", "item", "item"]
        )

    def test_a_map_value_is_an_item_and_a_map_key_is_a_map_key(self):
        v = MapValidator(SizeValidator(1), TypesValidator(int))

        value_result, _ = explain(v, {"a": "x"})
        key_result, key_visitor = explain(v, {"ab": 1})

        self.assertEqual(value_result, "a>leaf:TYPE")
        self.assertEqual(key_result, "key:ab>leaf:SIZE")
        self.assertEqual(key_visitor.calls[-1][0], "map_key")
        self.assertEqual(key_visitor.calls[-1][2:], ("ab", "leaf:SIZE"))

    def test_the_visitor_decides_what_is_built(self):
        class Counter(ErrorVisitor[int]):
            def leaf(self, validator: t.Any, err: ValueError) -> int:
                return 1

            def item(self, validator: t.Any, key: t.Any, inner: int) -> int:
                return inner + 10

        v = DictValidator(a=ListValidator(TypesValidator(int)))

        result = v.explain(error_of(v, {"a": ["x"]}), Counter())

        self.assertEqual(result, 21)


class ForeignTestCase(TestCase):
    def test_a_function_under_a_dict_key_is_the_source(self):
        v = DictValidator(a=reject)

        result, visitor = explain(v, {"a": 5})

        self.assertEqual(result, "a>foreign:reject:5")
        call = visitor.calls[0]
        self.assertEqual(call[0], "foreign")
        self.assertIs(call[1], reject)
        self.assertEqual(call[2].args, ("nope",))
        self.assertEqual(call[3], 5)

    def test_a_function_in_a_list_a_tuple_and_a_map(self):
        cases: list[tuple[t.Any, t.Any, str]] = [
            (ListValidator(reject), [5], "0>foreign:reject:5"),
            (TupleValidator(reject), (5,), "0>foreign:reject:5"),
            (
                MapValidator(TypesValidator(str), reject),
                {"k": 5},
                "k>foreign:reject:5",
            ),
            (
                MapValidator(reject, TypesValidator(str)),
                {5: "v"},
                "key:5>foreign:reject:5",
            ),
        ]
        for validator, value, expected in cases:
            with self.subTest(expected=expected):
                result, visitor = explain(validator, value)
                self.assertEqual(result, expected)
                foreign_call = next(
                    c for c in visitor.calls if c[0] == "foreign"
                )
                self.assertIs(foreign_call[1], reject)

    def test_a_function_alternative_of_a_disjunction_is_the_source(self):
        v = TypesValidator(str) | reject

        result, visitor = explain(v, 5)

        self.assertEqual(result, "any_of[leaf:TYPE,foreign:reject:5]")

    def test_a_function_inside_a_conjunction_has_the_validator_as_the_source(
        self,
    ):
        inner = TypesValidator(int) & reject
        v = DictValidator(a=inner)

        result, visitor = explain(v, {"a": 5})

        self.assertEqual(result, "a>foreign:type:5")
        foreign_call = next(c for c in visitor.calls if c[0] == "foreign")
        self.assertIs(foreign_call[1], v.items_validators["a"])

    def test_a_function_inside_a_root_conjunction_has_an_unknown_value(self):
        v = TypesValidator(int) & reject

        result, visitor = explain(v, 5)

        self.assertEqual(result, "foreign:type:UNKNOWN")
        self.assertIs(visitor.calls[0][1], v)
        self.assertIs(visitor.calls[0][3], UNKNOWN)

    def test_odd_errors_of_functions_go_to_foreign(self):
        cases: list[tuple[t.Callable[[t.Any], None], str]] = [
            (reject_without_args, "a>foreign:reject_without_args:5"),
            (reject_with_own_error, "a>foreign:reject_with_own_error:5"),
        ]
        for func, expected in cases:
            with self.subTest(func=func.__name__):
                result, visitor = explain(DictValidator(a=func), {"a": 5})
                self.assertEqual(result, expected)

    def test_an_own_exception_of_a_validator_goes_to_foreign(self):
        v = DictValidator(a=RaisingOwnErrorValidator())

        result, visitor = explain(v, {"a": 5})

        self.assertEqual(result, "a>foreign:raising_own_error:5")
        self.assertIs(visitor.calls[0][1], v.items_validators["a"])
        self.assertIsInstance(visitor.calls[0][2], MyError)

    def test_an_error_of_a_foreign_shape_at_the_root_has_an_unknown_value(self):
        v = TypesValidator(int)
        err = ValueError("odd")
        visitor = RecordingVisitor()

        result = v.explain(err, visitor)

        self.assertEqual(result, "foreign:type:UNKNOWN")
        self.assertEqual(len(visitor.calls), 1)
        call = visitor.calls[0]
        self.assertIs(call[1], v)
        self.assertIs(call[2], err)
        self.assertIs(call[3], UNKNOWN)

    def test_odd_shapes_at_the_root_go_to_foreign(self):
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
                visitor = RecordingVisitor()
                v.explain(err, visitor)
                self.assertEqual([c[0] for c in visitor.calls], ["foreign"])
                self.assertIs(visitor.calls[0][2], err)
                self.assertIs(visitor.calls[0][3], UNKNOWN)


class ExplainErrorTestCase(TestCase):
    def test_an_error_of_a_known_validator_is_decoded_by_the_owner(self):
        v = SizeValidator(2)
        other = TypesValidator(int)
        err = error_of(v, "abc")
        visitor = RecordingVisitor()

        result = explain_error(err, visitor, other, "abc")

        self.assertEqual(result, "leaf:SIZE")
        self.assertEqual(visitor.calls, [("leaf", v, err)])

    def test_a_foreign_error_gets_the_given_source_and_value(self):
        err = ValueError("odd")
        visitor = RecordingVisitor()

        explain_error(err, visitor, reject, 7)

        self.assertEqual(visitor.calls, [("foreign", reject, err, 7)])

    def test_the_value_defaults_to_unknown(self):
        err = ValueError("odd")
        visitor = RecordingVisitor()

        explain_error(err, visitor, reject)

        self.assertIs(visitor.calls[0][3], UNKNOWN)


class CustomLeafTestCase(TestCase):
    def test_a_custom_leaf_is_a_leaf_with_no_extra_code(self):
        v = HelloWorldValidator()

        result, visitor = explain(v, 1)

        self.assertEqual(result, "leaf:HELLO_WORLD")
        self.assertIs(visitor.calls[0][1], v)

    def test_a_custom_leaf_in_a_structure_is_an_item(self):
        v = ListValidator(HelloWorldValidator())

        result, _ = explain(v, [1])

        self.assertEqual(result, "0>leaf:HELLO_WORLD")
