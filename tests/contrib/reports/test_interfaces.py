import typing as t
from unittest import TestCase

from validation import (
    AnyOfValidator,
    BaseValidator,
    BaseValueValidator,
    DictValidator,
    ListValidator,
    MapValidator,
    NotValidator,
    SetValidator,
    SizeValidator,
    TupleValidator,
    TypesValidator,
)
from validation.contrib.reports.interfaces import ErrorVisitor
from validation.errors import UNKNOWN
from validation.structural import (
    CollectionItemsValidator,
    DictValueValidator,
    MapItemsValidator,
    TupleValueValidator,
)


class MyError(ValueError):
    pass


class PlainValidator(BaseValueValidator):
    """A custom validator that does not override `accept`."""

    def validate(self, value: t.Any) -> None:
        raise ValueError(self.ERR_CODE, self, value)


class CustomStructuralValidator(BaseValueValidator):
    """A custom structural validator: it asks for `visit_custom`."""

    def validate(self, value: t.Any) -> None:
        raise ValueError(self.ERR_CODE, self, value)

    def accept(self, visitor: ErrorVisitor, err: ValueError) -> t.Any:
        return visitor.visit_custom(self, err)


class RaisingOwnErrorValidator(BaseValueValidator):
    def validate(self, value: t.Any) -> None:
        raise MyError("boom")


def reject(value: t.Any) -> None:
    raise ValueError("nope")


def error_of(validator: t.Any, value: t.Any) -> ValueError:
    try:
        validator(value)
    except ValueError as err:
        return err
    raise AssertionError("ValueError was not raised")


class RecordingVisitor(ErrorVisitor[str]):
    """Records the method it was called by and what it was given.

    It does not override `visit_custom`.
    """

    def __init__(self) -> None:
        self.calls: list[tuple[t.Any, ...]] = []

    def visit_leaf(self, validator: t.Any, err: ValueError) -> str:
        self.calls.append(("leaf", validator, err))
        return "leaf"

    def visit_not(self, validator: t.Any, err: ValueError) -> str:
        self.calls.append(("not", validator, err))
        return "not"

    def visit_any_of(self, validator: t.Any, err: ValueError) -> str:
        self.calls.append(("any_of", validator, err))
        return "any_of"

    def visit_tuple(self, validator: t.Any, err: ValueError) -> str:
        self.calls.append(("tuple", validator, err))
        return "tuple"

    def visit_collection(self, validator: t.Any, err: ValueError) -> str:
        self.calls.append(("collection", validator, err))
        return "collection"

    def visit_map(self, validator: t.Any, err: ValueError) -> str:
        self.calls.append(("map", validator, err))
        return "map"

    def visit_dict(self, validator: t.Any, err: ValueError) -> str:
        self.calls.append(("dict", validator, err))
        return "dict"

    def visit_foreign(
        self, source: t.Any, err: ValueError, value: t.Any
    ) -> str:
        self.calls.append(("foreign", source, err, value))
        return "foreign"


class WalkingVisitor(ErrorVisitor[str]):
    """Walks the error through the public API of the validators."""

    def __init__(self) -> None:
        self.foreign_calls: list[tuple[t.Any, t.Any]] = []

    def visit_leaf(self, validator: BaseValidator, err: ValueError) -> str:
        return f"leaf:{err.args[0]}"

    def visit_not(self, validator: NotValidator, err: ValueError) -> str:
        return f"not:{err.args[0]}"

    def visit_any_of(self, validator: AnyOfValidator, err: ValueError) -> str:
        value = err.args[2]
        parts = [
            self.visit(inner, source=member, value=value)
            for member, inner in zip(validator.members, err.args[3:])
        ]
        return "any_of[" + ",".join(parts) + "]"

    def visit_tuple(
        self, validator: TupleValueValidator, err: ValueError
    ) -> str:
        _, _, item, ind, inner = err.args
        source = validator.items_validators[ind]
        return f"{ind}>" + self.visit(inner, source=source, value=item)

    def visit_collection(
        self, validator: CollectionItemsValidator, err: ValueError
    ) -> str:
        _, _, item, ind, inner = err.args
        return f"{ind}>" + self.visit(
            inner, source=validator.validator, value=item
        )

    def visit_map(self, validator: MapItemsValidator, err: ValueError) -> str:
        code, _, item, key, inner = err.args
        if code == validator.ERR_MAP_KEY:
            source, prefix = validator.key_validator, f"key:{key}>"
        else:
            source, prefix = validator.value_validator, f"{key}>"
        return prefix + self.visit(inner, source=source, value=item)

    def visit_dict(self, validator: DictValueValidator, err: ValueError) -> str:
        if err.args[0] == validator.ERR_MISSING_KEY:
            return f"{err.args[3]}>" + self.visit_leaf(validator, err)
        _, _, item, key, inner = err.args
        source = validator.items_validators[key]
        return f"{key}>" + self.visit(inner, source=source, value=item)

    def visit_foreign(
        self, source: t.Any, err: ValueError, value: t.Any
    ) -> str:
        self.foreign_calls.append((source, value))
        return f"foreign:{value!r}"


class InterfaceTestCase(TestCase):
    def test_it_is_generic_over_its_result(self):
        self.assertIsNotNone(ErrorVisitor[str])
        self.assertTrue(issubclass(RecordingVisitor, ErrorVisitor))

    def test_every_visit_method_raises_not_implemented_by_default(self):
        v = TypesValidator(int)
        err = ValueError("TYPE", v, "x", (int,))
        visitor: ErrorVisitor[t.Any] = ErrorVisitor()
        calls: dict[str, t.Callable[[], t.Any]] = {
            "visit_leaf": lambda: visitor.visit_leaf(v, err),
            "visit_custom": lambda: visitor.visit_custom(v, err),
            "visit_not": lambda: visitor.visit_not(v, err),
            "visit_any_of": lambda: visitor.visit_any_of(v, err),
            "visit_tuple": lambda: visitor.visit_tuple(v, err),
            "visit_collection": lambda: visitor.visit_collection(v, err),
            "visit_map": lambda: visitor.visit_map(v, err),
            "visit_dict": lambda: visitor.visit_dict(v, err),
            "visit_foreign": lambda: visitor.visit_foreign(v, err, "x"),
        }
        for name, call in calls.items():
            with self.subTest(method=name):
                with self.assertRaises(NotImplementedError):
                    call()

    def test_visit_with_a_visitor_that_lacks_a_method_raises(self):
        v = TypesValidator(int)

        with self.assertRaises(NotImplementedError):
            ErrorVisitor().visit(error_of(v, "x"), source=v)

    def test_the_source_and_the_value_default_to_none_and_unknown(self):
        err = ValueError("odd")
        visitor = RecordingVisitor()

        visitor.visit(err)

        self.assertEqual(visitor.calls, [("foreign", None, err, UNKNOWN)])


class EachKindCallsItsMethodTestCase(TestCase):
    def test_an_inverted_failure_is_visit_not(self):
        v = ~SizeValidator(3)
        err = error_of(v, "abc")
        visitor = RecordingVisitor()

        result = visitor.visit(err, source=v)

        self.assertEqual(result, "not")
        self.assertEqual(visitor.calls, [("not", v, err)])

    def test_a_failed_disjunction_is_visit_any_of(self):
        v = TypesValidator(int) | SizeValidator(1)
        err = error_of(v, "ab")
        visitor = RecordingVisitor()

        result = visitor.visit(err, source=v)

        self.assertEqual(result, "any_of")
        self.assertEqual(visitor.calls, [("any_of", v, err)])

    def test_a_tuple_item_failure_is_visit_tuple(self):
        v = TupleValidator(TypesValidator(int))
        err = error_of(v, ("x",))
        visitor = RecordingVisitor()

        result = visitor.visit(err, source=v)

        self.assertEqual(result, "tuple")
        self.assertEqual(len(visitor.calls), 1)
        name, owner, given = visitor.calls[0]
        self.assertEqual(name, "tuple")
        self.assertIsInstance(owner, TupleValueValidator)
        self.assertIs(given, err)

    def test_list_and_set_item_failures_are_visit_collection(self):
        cases: list[tuple[t.Any, t.Any]] = [
            (ListValidator(TypesValidator(int)), ["x"]),
            (SetValidator(TypesValidator(int)), {"x"}),
        ]
        for validator, value in cases:
            with self.subTest(validator=type(validator).__name__):
                err = error_of(validator, value)
                visitor = RecordingVisitor()

                result = visitor.visit(err, source=validator)

                self.assertEqual(result, "collection")
                self.assertEqual(len(visitor.calls), 1)
                name, owner, given = visitor.calls[0]
                self.assertEqual(name, "collection")
                self.assertIsInstance(owner, CollectionItemsValidator)
                self.assertIs(given, err)

    def test_a_map_value_and_a_map_key_failure_are_visit_map(self):
        v = MapValidator(SizeValidator(1), TypesValidator(int))
        for value in ({"a": "x"}, {"ab": 1}):
            with self.subTest(value=value):
                err = error_of(v, value)
                visitor = RecordingVisitor()

                result = visitor.visit(err, source=v)

                self.assertEqual(result, "map")
                self.assertEqual(len(visitor.calls), 1)
                name, owner, given = visitor.calls[0]
                self.assertEqual(name, "map")
                self.assertIsInstance(owner, MapItemsValidator)
                self.assertIs(given, err)

    def test_a_bad_dict_value_and_a_missing_key_are_visit_dict(self):
        v = DictValidator(a=TypesValidator(int))
        for value in ({"a": "x"}, {}):
            with self.subTest(value=value):
                err = error_of(v, value)
                visitor = RecordingVisitor()

                result = visitor.visit(err, source=v)

                self.assertEqual(result, "dict")
                self.assertEqual(len(visitor.calls), 1)
                name, owner, given = visitor.calls[0]
                self.assertEqual(name, "dict")
                self.assertIsInstance(owner, DictValueValidator)
                self.assertIs(given, err)

    def test_any_other_validator_is_visit_leaf(self):
        validators: list[tuple[t.Any, t.Any]] = [
            (TypesValidator(int), "x"),
            (SizeValidator(1), "ab"),
            (TupleValidator(), (1,)),
            (ListValidator(TypesValidator(int)), 5),
            (DictValidator(), 5),
        ]
        for validator, value in validators:
            with self.subTest(validator=type(validator).__name__):
                err = error_of(validator, value)
                visitor = RecordingVisitor()

                visitor.visit(err, source=validator)

                self.assertEqual([c[0] for c in visitor.calls], ["leaf"])
                self.assertIs(visitor.calls[0][2], err)


class CustomValidatorTestCase(TestCase):
    def test_a_custom_validator_with_no_accept_reaches_visit_leaf(self):
        class CustomVisitor(RecordingVisitor):
            def visit_custom(self, validator: t.Any, err: ValueError) -> str:
                self.calls.append(("custom", validator, err))
                return "custom"

        v = PlainValidator()
        err = error_of(v, 1)
        visitor = CustomVisitor()

        visitor.visit(err, source=v)

        self.assertEqual(visitor.calls, [("leaf", v, err)])

    def test_a_custom_structural_validator_reaches_visit_custom(self):
        class CustomVisitor(RecordingVisitor):
            def visit_custom(self, validator: t.Any, err: ValueError) -> str:
                self.calls.append(("custom", validator, err))
                return "custom"

        v = CustomStructuralValidator()
        err = error_of(v, 1)
        visitor = CustomVisitor()

        result = visitor.visit(err, source=v)

        self.assertEqual(result, "custom")
        self.assertEqual(visitor.calls, [("custom", v, err)])

    def test_visit_custom_falls_back_to_visit_leaf(self):
        v = CustomStructuralValidator()
        err = error_of(v, 1)
        visitor = RecordingVisitor()

        result = visitor.visit(err, source=v)

        self.assertEqual(result, "leaf")
        self.assertEqual(visitor.calls, [("leaf", v, err)])

    def test_a_custom_validator_in_a_structure_is_reached(self):
        v = ListValidator(PlainValidator())

        result = WalkingVisitor().visit(error_of(v, [1]), source=v)

        self.assertEqual(result, "0>leaf:PLAIN")

    def test_accept_is_one_call_of_the_method_of_its_kind(self):
        v = SizeValidator(2)
        err = error_of(v, "abc")
        visitor = RecordingVisitor()

        result: str = v.accept(visitor, err)

        self.assertEqual(result, "leaf")
        self.assertEqual(visitor.calls, [("leaf", v, err)])


class WalkingTestCase(TestCase):
    def test_a_visitor_walks_nested_structures_by_the_public_api(self):
        v = DictValidator(
            tags=ListValidator(TupleValidator(TypesValidator(int)))
        )

        result = WalkingVisitor().visit(
            error_of(v, {"tags": [(1,), ("x",)]}), source=v
        )

        self.assertEqual(result, "tags>1>0>leaf:TYPE")

    def test_a_visitor_walks_the_alternatives_in_order(self):
        v = TypesValidator(int) | SizeValidator(1) | reject

        result = WalkingVisitor().visit(error_of(v, "ab"), source=v)

        self.assertEqual(result, "any_of[leaf:TYPE,leaf:SIZE,foreign:'ab']")

    def test_a_visitor_walks_map_values_and_keys(self):
        v = MapValidator(SizeValidator(1), TypesValidator(int))
        visitor = WalkingVisitor()

        by_value = visitor.visit(error_of(v, {"a": "x"}), source=v)
        by_key = visitor.visit(error_of(v, {"ab": 1}), source=v)

        self.assertEqual(by_value, "a>leaf:TYPE")
        self.assertEqual(by_key, "key:ab>leaf:SIZE")

    def test_a_visitor_walks_a_missing_key_and_an_inverted_item(self):
        v = DictValidator(a=TypesValidator(int), b=~TypesValidator(str))
        visitor = WalkingVisitor()

        missing = visitor.visit(error_of(v, {}), source=v)
        inverted = visitor.visit(error_of(v, {"a": 1, "b": "s"}), source=v)

        self.assertEqual(missing, "a>leaf:DICT_MISSING_KEY")
        self.assertEqual(inverted, "b>not:INVERTED")

    def test_the_members_of_the_nodes_are_what_the_visitor_reads(self):
        a, b = TypesValidator(int), SizeValidator(1)

        self.assertEqual((a | b).members, (a, b))
        self.assertEqual((a & b).members, (a, b))


class ForeignTestCase(TestCase):
    def test_a_function_under_a_dict_key_is_the_source_with_its_value(self):
        v = DictValidator(a=reject)
        visitor = WalkingVisitor()

        result = visitor.visit(error_of(v, {"a": 5}), source=v)

        self.assertEqual(result, "a>foreign:5")
        self.assertEqual(visitor.foreign_calls, [(reject, 5)])

    def test_a_function_in_a_list_a_tuple_and_a_map(self):
        cases: list[tuple[t.Any, t.Any, str]] = [
            (ListValidator(reject), [5], "0>foreign:5"),
            (TupleValidator(reject), (5,), "0>foreign:5"),
            (
                MapValidator(TypesValidator(str), reject),
                {"k": 5},
                "k>foreign:5",
            ),
            (
                MapValidator(reject, TypesValidator(str)),
                {5: "v"},
                "key:5>foreign:5",
            ),
        ]
        for validator, value, expected in cases:
            with self.subTest(expected=expected):
                visitor = WalkingVisitor()

                result = visitor.visit(
                    error_of(validator, value), source=validator
                )

                self.assertEqual(result, expected)
                self.assertEqual(visitor.foreign_calls, [(reject, 5)])

    def test_a_function_inside_a_conjunction_has_the_conjunction_as_source(
        self,
    ):
        inner = TypesValidator(int) & reject
        v = DictValidator(a=inner)
        visitor = WalkingVisitor()

        visitor.visit(error_of(v, {"a": 5}), source=v)

        self.assertEqual(visitor.foreign_calls, [(inner, 5)])

    def test_a_foreign_error_at_the_root_has_an_unknown_value(self):
        v = TypesValidator(int)
        err = ValueError("odd")
        visitor = RecordingVisitor()

        result = visitor.visit(err, source=v)

        self.assertEqual(result, "foreign")
        self.assertEqual(visitor.calls, [("foreign", v, err, UNKNOWN)])

    def test_a_function_inside_a_root_conjunction_is_foreign_with_unknown(self):
        v = TypesValidator(int) & reject
        err = error_of(v, 5)
        visitor = RecordingVisitor()

        visitor.visit(err, source=v)

        self.assertEqual(visitor.calls, [("foreign", v, err, UNKNOWN)])

    def test_the_given_source_and_value_reach_visit_foreign(self):
        err = ValueError("odd")
        visitor = RecordingVisitor()

        visitor.visit(err, source=reject, value=7)

        self.assertEqual(visitor.calls, [("foreign", reject, err, 7)])

    def test_a_custom_exception_of_a_validator_is_foreign(self):
        v = RaisingOwnErrorValidator()
        err = error_of(v, 5)
        visitor = RecordingVisitor()

        visitor.visit(err, source=v)

        self.assertEqual(visitor.calls, [("foreign", v, err, UNKNOWN)])

    def test_odd_shapes_go_to_visit_foreign(self):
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

                visitor.visit(err, source=v)

                self.assertEqual(visitor.calls, [("foreign", v, err, UNKNOWN)])
