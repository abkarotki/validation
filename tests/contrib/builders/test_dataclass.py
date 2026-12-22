import dataclasses as dc
import datetime
import pickle
import typing as t
from decimal import Decimal
from unittest import TestCase

import validation
from validation import DictValidator, NumericValidator
from validation.contrib.builders import from_dataclass
from validation.contrib.reports import ViolationBuilder

if t.TYPE_CHECKING:
    ...


@dc.dataclass
class Inner:
    port: int
    host: str = "localhost"


@dc.dataclass
class Outer:
    name: str
    inner: Inner


@dc.dataclass
class Holder:
    items: list[Inner]


@dc.dataclass
class Picklable:
    port: int
    tags: list[str]
    inner: Inner


@dc.dataclass
class Stringy:
    port: "int"
    tags: "list[str]"
    inner: "Inner"
    maybe: "int | None"
    note: "t.Optional[str]" = None


@dc.dataclass
class SelfRef:
    value: int
    child: "SelfRef"


@dc.dataclass
class SelfRefOptional:
    value: int
    child: "t.Optional[SelfRefOptional]"


class NotADataclass:
    port: int


@dc.dataclass
class MutualA:
    value: int
    other: "MutualB | None"


@dc.dataclass
class MutualB:
    value: int
    other: "MutualA | None"


@dc.dataclass
class Siblings:
    first: Inner
    second: Inner
    many: list[Inner]


GenericItem = t.TypeVar("GenericItem")


@dc.dataclass
class GenericBox(t.Generic[GenericItem]):
    item: int


def build(annotation: t.Any, **extra: t.Any) -> tuple[DictValidator, type]:
    cls = dc.make_dataclass("Made", [("x", annotation, dc.field(**extra))])
    return from_dataclass(cls), cls


def fails(testcase: TestCase, v: t.Any, value: t.Any) -> ValueError:
    with testcase.assertRaises(ValueError) as err_cm:
        v(value)
    testcase.assertIs(type(err_cm.exception), ValueError)
    return err_cm.exception


class FromDataclassBasicsTestCase(TestCase):
    def test_it_returns_a_dict_validator(self):
        v = from_dataclass(Inner)

        self.assertIsInstance(v, DictValidator)
        self.assertEqual(set(v.items_validators), {"port", "host"})

    def test_a_dict_by_the_contract_passes(self):
        v = from_dataclass(Inner)

        v({"port": 8080, "host": "example.com"})

    def test_a_wrong_type_of_a_value_fails(self):
        v = from_dataclass(Inner)

        err = fails(self, v, {"port": "8080", "host": "example.com"})

        self.assertEqual(err.args[0], "DICT_ITEM")
        self.assertEqual(err.args[3], "port")
        self.assertEqual(err.args[4].args[0], "TYPE")

    def test_extra_keys_are_not_checked(self):
        v = from_dataclass(Inner)

        v({"port": 1, "host": "h", "unknown": object()})

    def test_an_instance_of_the_dataclass_is_not_accepted(self):
        v = from_dataclass(Inner)

        fails(self, v, Inner(port=1))

    def test_a_non_dict_is_not_accepted(self):
        v = from_dataclass(Inner)

        values: list[t.Any] = [None, [], "text", 1]
        for value in values:
            with self.subTest(value=value):
                fails(self, v, value)

    def test_the_input_is_not_turned_into_an_object(self):
        v = from_dataclass(Inner)
        data = {"port": 1}

        result = v(data)

        self.assertIsNone(result)
        self.assertEqual(data, {"port": 1})

    def test_a_missing_key_without_default_fails(self):
        v = from_dataclass(Inner)

        err = fails(self, v, {"host": "h"})

        self.assertEqual(err.args[0], "DICT_MISSING_KEY")
        self.assertEqual(err.args[3], "port")

    def test_a_none_for_a_field_without_default_fails(self):
        v = from_dataclass(Inner)

        fails(self, v, {"port": None})


class FromDataclassDefaultsTestCase(TestCase):
    def test_a_missing_key_of_a_field_with_default_passes(self):
        v = from_dataclass(Inner)

        v({"port": 1})

    def test_a_missing_key_of_a_field_with_default_factory_passes(self):
        v, _ = build(list[int], default_factory=list)

        v({})
        v({"x": [1]})

    def test_a_present_value_of_a_field_with_default_is_checked(self):
        v = from_dataclass(Inner)

        err = fails(self, v, {"port": 1, "host": 5})

        self.assertEqual(err.args[3], "host")

    def test_an_explicit_none_of_a_field_with_default_is_checked(self):
        v = from_dataclass(Inner)

        err = fails(self, v, {"port": 1, "host": None})

        self.assertEqual(err.args[3], "host")

    def test_an_explicit_none_passes_where_the_type_allows_it(self):
        v, _ = build(t.Optional[int], default=None)

        v({})
        v({"x": None})
        v({"x": 1})
        fails(self, v, {"x": "a"})

    def test_a_field_with_init_false_is_skipped(self):
        cls = dc.make_dataclass(
            "Made",
            [
                ("a", int),
                ("b", int, dc.field(init=False, default=0)),
                ("c", int, dc.field(init=False)),
            ],
        )

        v = from_dataclass(cls)

        self.assertEqual(set(v.items_validators), {"a"})
        v({"a": 1})
        v({"a": 1, "b": "wrong", "c": "wrong"})


class FromDataclassScalarTypesTestCase(TestCase):
    def test_a_field_is_checked_by_isinstance_of_its_type(self):
        now = datetime.datetime(2020, 1, 2, 3, 4)
        cases: list[tuple[t.Any, list[t.Any], list[t.Any]]] = [
            (bool, [True, False], [1, 0, "x"]),
            (int, [1, True], [1.0, "1", Decimal(1)]),
            (float, [1.0], [1, "1.0", Decimal("1.0")]),
            (str, ["a", ""], [1, b"a"]),
            (Decimal, [Decimal("1.5")], [1, 1.5, "1.5"]),
            (datetime.date, [now.date()], ["2020-01-02", 1]),
            (datetime.time, [now.time()], ["03:04", 1]),
            (datetime.datetime, [now], [now.date(), "2020-01-02"]),
        ]
        for annotation, good, bad in cases:
            v, _ = build(annotation)
            for value in good:
                with self.subTest(type=annotation, good=value):
                    v({"x": value})
            for value in bad:
                with self.subTest(type=annotation, bad=value):
                    err = fails(self, v, {"x": value})
                    self.assertEqual(err.args[4].args[0], "TYPE")

    def test_a_float_field_rejects_an_int_and_accepts_a_float(self):
        v, _ = build(float)

        v({"x": 1.0})
        fails(self, v, {"x": 1})

    def test_an_int_field_accepts_a_bool(self):
        v, _ = build(int)

        v({"x": True})

    def test_a_bool_field_rejects_an_int(self):
        v, _ = build(bool)

        fails(self, v, {"x": 1})

    def test_none_type_accepts_only_none(self):
        v, _ = build(None)

        v({"x": None})
        fails(self, v, {"x": 0})
        fails(self, v, {"x": ""})

    def test_any_accepts_any_value(self):
        v, _ = build(t.Any)

        for value in (1, "a", [1], object()):
            with self.subTest(value=value):
                v({"x": value})

    def test_any_keeps_the_key_required(self):
        v, _ = build(t.Any)

        v({"x": None})
        err = fails(self, v, {})
        self.assertEqual(err.args[3], "x")
        violation = ViolationBuilder().visit(err, source=v)
        self.assertEqual(violation.code, "DICT_MISSING_KEY")
        self.assertEqual(violation.path, ("x",))

    def test_any_with_a_default_may_be_missing(self):
        v, _ = build(t.Any, default=1)

        v({})


class FromDataclassCompositeTypesTestCase(TestCase):
    def test_a_union_accepts_any_of_the_alternatives(self):
        for annotation in (int | str, t.Union[int, str]):
            v, _ = build(annotation)
            with self.subTest(annotation=annotation):
                v({"x": 1})
                v({"x": "a"})
                fails(self, v, {"x": 1.5})
                fails(self, v, {"x": None})

    def test_an_optional_accepts_none(self):
        for annotation in (int | None, t.Optional[int]):
            v, _ = build(annotation)
            with self.subTest(annotation=annotation):
                v({"x": None})
                v({"x": 1})
                fails(self, v, {"x": "a"})

    def test_an_optional_key_without_default_is_required(self):
        v, _ = build(int | None)

        v({"x": None})
        err = fails(self, v, {})
        violation = ViolationBuilder().visit(err, source=v)
        self.assertEqual(violation.code, "DICT_MISSING_KEY")
        self.assertEqual(violation.path, ("x",))

    def test_a_literal_accepts_only_its_values(self):
        v, _ = build(t.Literal["a", "b"])

        v({"x": "a"})
        v({"x": "b"})
        err = fails(self, v, {"x": "c"})
        self.assertEqual(err.args[4].args[0], "VALUES")

    def test_a_list_checks_its_items(self):
        v, _ = build(list[int])

        v({"x": []})
        v({"x": [1, 2]})
        fails(self, v, {"x": [1, "a"]})
        fails(self, v, {"x": (1, 2)})
        fails(self, v, {"x": 1})

    def test_a_set_checks_its_items(self):
        v, _ = build(set[int])

        v({"x": {1, 2}})
        fails(self, v, {"x": {1, "a"}})
        fails(self, v, {"x": [1]})

    def test_a_frozenset_is_not_supported(self):
        with self.assertRaises(TypeError) as ctx:
            build(frozenset[int])

        self.assertIn("frozenset", str(ctx.exception))

    def test_a_dict_checks_keys_and_values(self):
        v, _ = build(dict[str, int])

        v({"x": {}})
        v({"x": {"a": 1}})
        fails(self, v, {"x": {"a": "b"}})
        fails(self, v, {"x": {1: 1}})
        fails(self, v, {"x": []})

    def test_a_variadic_tuple_checks_its_items(self):
        v, _ = build(tuple[int, ...])

        v({"x": ()})
        v({"x": (1, 2, 3)})
        fails(self, v, {"x": (1, "a")})
        fails(self, v, {"x": 1})

    def test_a_fixed_tuple_checks_size_and_items(self):
        v, _ = build(tuple[int, str])

        v({"x": (1, "a")})
        fails(self, v, {"x": (1,)})
        fails(self, v, {"x": (1, "a", 2)})
        fails(self, v, {"x": ("a", 1)})
        fails(self, v, {"x": [1, "a"]})

    def test_a_bare_typing_alias_is_checked_by_its_type_only(self):
        for annotation, good, bad in (
            (t.List, [1, "a"], (1,)),
            (t.Dict, {1: "a"}, []),
            (t.Set, {1, "a"}, [1]),
            (t.Tuple, (1, 2), [1, 2]),
        ):
            v, _ = build(annotation)
            with self.subTest(annotation=annotation):
                v({"x": good})
                err = fails(self, v, {"x": bad})
                self.assertEqual(err.args[4].args[0], "TYPE")

    def test_a_literal_compares_by_equality(self):
        v, _ = build(t.Literal[1])

        v({"x": 1})
        v({"x": True})
        fails(self, v, {"x": 2})

    def test_a_bare_container_is_checked_by_its_type_only(self):
        for annotation, good, bad in (
            (list, [1, "a"], (1,)),
            (dict, {1: "a"}, []),
            (set, {1, "a"}, [1]),
            (tuple, (1, "a"), [1]),
        ):
            v, _ = build(annotation)
            with self.subTest(annotation=annotation):
                v({"x": good})
                fails(self, v, {"x": bad})

    def test_containers_nest(self):
        v, _ = build(dict[str, list[int | None]])

        v({"x": {"a": [1, None]}})
        fails(self, v, {"x": {"a": [1, "b"]}})


class FromDataclassNestedTestCase(TestCase):
    def test_a_nested_dataclass_is_checked_as_a_nested_dict(self):
        v = from_dataclass(Outer)

        v({"name": "n", "inner": {"port": 1}})
        fails(self, v, {"name": "n", "inner": {"port": "x"}})
        fails(self, v, {"name": "n", "inner": {}})
        fails(self, v, {"name": "n", "inner": None})

    def test_a_nested_object_is_not_accepted(self):
        v = from_dataclass(Outer)

        fails(self, v, {"name": "n", "inner": Inner(port=1)})

    def test_an_error_is_reported_by_the_path_of_the_nested_keys(self):
        v = from_dataclass(Outer)

        err = fails(self, v, {"name": "n", "inner": {"port": "x"}})
        violation = ViolationBuilder().visit(err, source=v)

        self.assertEqual(violation.path, ("inner", "port"))
        self.assertEqual(violation.code, "TYPE")

    def test_a_missing_nested_key_is_reported_by_its_path(self):
        v = from_dataclass(Outer)

        err = fails(self, v, {"name": "n", "inner": {"host": "h"}})
        violation = ViolationBuilder().visit(err, source=v)

        self.assertEqual(violation.code, "DICT_MISSING_KEY")
        self.assertEqual(violation.path, ("inner", "port"))

    def test_a_list_of_dataclasses_reports_the_index(self):
        v = from_dataclass(Holder)

        v({"items": [{"port": 1}, {"port": 2, "host": "h"}]})
        err = fails(self, v, {"items": [{"port": 1}, {"port": "x"}]})
        violation = ViolationBuilder().visit(err, source=v)

        self.assertEqual(violation.path, ("items", 1, "port"))

    def test_an_optional_nested_dataclass_accepts_none(self):
        v, _ = build(t.Optional[Inner])

        v({"x": None})
        v({"x": {"port": 1}})
        fails(self, v, {"x": {"port": "a"}})


class FromDataclassAnnotatedTestCase(TestCase):
    def test_the_validators_of_the_metadata_run_after_the_type(self):
        positive = NumericValidator(min=0, is_min_included=True)
        v, _ = build(t.Annotated[int, positive])

        v({"x": 5})
        err = fails(self, v, {"x": -1})
        self.assertEqual(err.args[4].args[0], "RANGE")

    def test_a_failed_type_is_reported_before_a_failed_validator(self):
        calls: list[t.Any] = []

        def record(value: t.Any) -> None:
            calls.append(value)
            raise ValueError("RECORD", None, value)

        v, _ = build(t.Annotated[int, record])

        err = fails(self, v, {"x": "text"})

        self.assertEqual(err.args[4].args[0], "TYPE")
        self.assertEqual(calls, [])

    def test_the_validators_run_in_the_order_of_the_metadata(self):
        calls: list[str] = []

        def first(value: t.Any) -> None:
            calls.append("first")

        def second(value: t.Any) -> None:
            calls.append("second")

        v, _ = build(t.Annotated[int, first, second])

        v({"x": 1})

        self.assertEqual(calls, ["first", "second"])

    def test_the_first_failed_validator_stops_the_chain(self):
        calls: list[str] = []

        def first(value: t.Any) -> None:
            calls.append("first")
            raise ValueError("FIRST", None, value)

        def second(value: t.Any) -> None:
            calls.append("second")

        v, _ = build(t.Annotated[int, first, second])

        err = fails(self, v, {"x": 1})

        self.assertEqual(err.args[4].args[0], "FIRST")
        self.assertEqual(calls, ["first"])

    def test_non_callable_metadata_is_ignored(self):
        v, _ = build(t.Annotated[int, "doc", 42, None])

        v({"x": 1})
        fails(self, v, {"x": "a"})

    def test_annotated_inside_a_list_is_checked_per_item(self):
        positive = NumericValidator(min=0, is_min_included=True)
        v, _ = build(list[t.Annotated[int, positive]])

        v({"x": [1, 2]})
        fails(self, v, {"x": [1, -2]})

    def test_a_validator_inside_annotated_optional_gets_none_too(self):
        seen: list[t.Any] = []

        def record(value: t.Any) -> None:
            seen.append(value)

        v, _ = build(t.Annotated[int | None, record])

        v({"x": None})
        v({"x": 1})

        self.assertEqual(seen, [None, 1])

    def test_a_validator_inside_an_optional_annotated_skips_none(self):
        seen: list[t.Any] = []

        def record(value: t.Any) -> None:
            seen.append(value)

        v, _ = build(t.Annotated[int, record] | None)

        v({"x": None})
        v({"x": 1})
        fails(self, v, {"x": "a"})

        self.assertEqual(seen, [1])

    def test_a_validator_failure_is_reported_with_its_path(self):
        positive = NumericValidator(min=0, is_min_included=True)

        @dc.dataclass
        class Local:
            port: t.Annotated[int, positive]

        v = from_dataclass(Local)

        err = fails(self, v, {"port": -1})
        violation = ViolationBuilder().visit(err, source=v)

        self.assertEqual(violation.path, ("port",))
        self.assertEqual(violation.code, "RANGE")


class FromDataclassAnnotationsTestCase(TestCase):
    def test_string_annotations_are_resolved(self):
        v = from_dataclass(Stringy)

        good = {
            "port": 1,
            "tags": ["a"],
            "inner": {"port": 2},
            "maybe": None,
        }
        v(good)
        v({**good, "note": "n"})
        fails(self, v, {**good, "port": "x"})
        fails(self, v, {**good, "tags": [1]})
        fails(self, v, {**good, "inner": {"port": "x"}})
        fails(self, v, {**good, "maybe": "x"})
        fails(self, v, {**good, "note": 1})


class FromDataclassBuildErrorsTestCase(TestCase):
    def test_an_unsupported_field_type_raises_type_error(self):
        for label, annotation in (
            ("complex", complex),
            ("NotADataclass", NotADataclass),
        ):
            with self.subTest(type=label):
                cls = dc.make_dataclass("Made", [("weird", annotation)])
                with self.assertRaises(TypeError) as err_cm:
                    from_dataclass(cls)
                message = str(err_cm.exception)
                self.assertIn("weird", message)
                self.assertIn(label.lower(), message.lower())

    def test_an_unsupported_type_inside_a_container_raises_type_error(self):
        cls = dc.make_dataclass("Made", [("weird", list[complex])])

        with self.assertRaises(TypeError) as err_cm:
            from_dataclass(cls)

        self.assertIn("weird", str(err_cm.exception))

    def test_an_unsupported_type_in_a_nested_dataclass_raises(self):
        inner = dc.make_dataclass("In", [("weird", complex)])
        outer = dc.make_dataclass("Out", [("inner", inner)])

        with self.assertRaises(TypeError):
            from_dataclass(outer)

    def test_a_self_referencing_dataclass_raises_type_error(self):
        for cls in (SelfRef, SelfRefOptional):
            with self.subTest(cls=cls.__name__):
                with self.assertRaises(TypeError) as err_cm:
                    from_dataclass(cls)
                self.assertIn("child", str(err_cm.exception))

    def test_an_indirect_self_reference_raises_type_error(self):
        for cls, field in ((MutualA, "other"), (MutualB, "other")):
            with self.subTest(cls=cls.__name__):
                with self.assertRaises(TypeError) as err_cm:
                    from_dataclass(cls)
                self.assertIn(field, str(err_cm.exception))

    def test_the_same_dataclass_used_twice_is_not_a_recursion(self):
        v = from_dataclass(Siblings)

        v(
            {
                "first": {"port": 1},
                "second": {"port": 2},
                "many": [{"port": 3}],
            }
        )
        fails(
            self,
            v,
            {"first": {"port": 1}, "second": {"port": "x"}, "many": []},
        )

    def test_an_unresolvable_string_annotation_raises_type_error(self):
        @dc.dataclass
        class LocalItem:
            port: int

        @dc.dataclass
        class LocalHolder:
            item: "LocalItem"

        with self.assertRaises(TypeError) as err_cm:
            from_dataclass(LocalHolder)

        self.assertIn("LocalHolder", str(err_cm.exception))

    def test_a_parametrised_generic_dataclass_raises_type_error(self):
        with self.assertRaises(TypeError):
            from_dataclass(GenericBox[int])

    def test_a_required_annotation_raises_type_error(self):
        cls = dc.make_dataclass("Made", [("x", t.Required[int])])

        with self.assertRaises(TypeError) as err_cm:
            from_dataclass(cls)

        self.assertIn("x", str(err_cm.exception))

    def test_a_non_dataclass_raises_type_error(self):
        for arg in (NotADataclass, int, "Inner", None):
            with self.subTest(arg=arg):
                with self.assertRaises(TypeError):
                    from_dataclass(arg)  # type: ignore[arg-type]  # on purpose


class FromDataclassResultTestCase(TestCase):
    def test_the_result_survives_pickle(self):
        v = from_dataclass(Picklable)

        restored = pickle.loads(pickle.dumps(v))

        restored({"port": 1, "tags": ["a"], "inner": {"port": 2}})
        fails(self, restored, {"port": "x", "tags": [], "inner": {"port": 2}})

    def test_the_items_validators_cannot_be_changed(self):
        v = from_dataclass(Inner)

        with self.assertRaises(TypeError):
            v.items_validators["port"] = (  # type: ignore[index]  # on purpose
                validation.presets.str_type_validator
            )

        fails(self, v, {"port": "x"})

    def test_the_result_composes_with_other_validators(self):
        v = from_dataclass(Inner) | validation.presets.none_validator

        v(None)
        v({"port": 1})
        fails(self, v, {"port": "x"})

    def test_building_twice_gives_equal_behaviour(self):
        first = from_dataclass(Outer)
        second = from_dataclass(Outer)

        for v in (first, second):
            v({"name": "n", "inner": {"port": 1}})
            fails(self, v, {"name": "n", "inner": {"port": "x"}})
