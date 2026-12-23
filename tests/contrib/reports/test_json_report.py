import enum
import json
import typing as t
from decimal import Decimal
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
from validation.contrib.reports import (
    JsonReportBuilder,
    Violation,
    ViolationBuilder,
    violation_schema,
)
from validation.contrib.reports.builder import ReportBuilder
from validation.contrib.reports.interfaces import ErrorVisitor

SECRET = "s3cr3t-p4ssw0rd"
DEFAULT_REF = "#/components/schemas/Violation"
STRING_KEYS = {"code", "rule", "message", "value_type"}
ALL_KEYS = STRING_KEYS | {"path", "alternatives"}


class MyError(ValueError):
    pass


class HelloWorldValidator(BaseValueValidator):
    def validate(self, value: t.Any) -> None:
        raise ValueError(self.ERR_CODE, self, value)


class DescribedValidator(BaseValueValidator):
    def validate(self, value: t.Any) -> None:
        raise ValueError(self.ERR_CODE, self, value, 7)

    def describe(self, err: ValueError) -> str:
        return f"Seven is expected, got {err.args[3]}"


def check_even(value: t.Any) -> None:
    if value % 2:
        raise ValueError("odd")


def raising_no_args(value: t.Any) -> None:
    raise ValueError()


def raising_own(value: t.Any) -> None:
    raise MyError("custom")


def reject(value: t.Any) -> None:
    raise ValueError("nope")


def error_of(validator: t.Any, value: t.Any) -> ValueError:
    try:
        validator(value)
    except ValueError as err:
        return err
    raise AssertionError("ValueError was not raised")


def report_of(validator: t.Any, value: t.Any) -> dict[str, t.Any]:
    err = error_of(validator, value)
    return JsonReportBuilder().visit(err, source=validator)


def json_key(key: t.Hashable) -> t.Any:
    return key if isinstance(key, (str, int)) else str(key)


def expected_dict(violation: Violation) -> dict[str, t.Any]:
    result: dict[str, t.Any] = {
        "code": violation.code,
        "rule": violation.rule,
        "message": violation.message,
        "value_type": violation.value_type,
        "path": [json_key(key) for key in violation.path],
    }
    if violation.alternatives:
        result["alternatives"] = [
            expected_dict(alt) for alt in violation.alternatives
        ]
    return result


def check_shape(test: TestCase, report: t.Any) -> None:
    """Checks a report against the shape of the design, recursively."""
    test.assertIsInstance(report, dict)
    test.assertLessEqual(set(report), ALL_KEYS)
    DictValidator(
        code=TypesValidator(str),
        rule=TypesValidator(str),
        message=TypesValidator(str),
        value_type=TypesValidator(str),
        path=ListValidator(TypesValidator(str, int)),
    )(report)
    if "alternatives" in report:
        ListValidator(vp.dict_type_validator)(report["alternatives"])
        test.assertTrue(report["alternatives"])
        for alt in report["alternatives"]:
            check_shape(test, alt)


def user_validator() -> DictValidator:
    return DictValidator(
        login=TypesValidator(str) & SizeRangeValidator(max=8, min=3),
        tags=ListValidator(StringRegexValidator(r"^[a-z]+$")),
        pair=TupleValidator(
            NumericValidator(min=0, is_min_included=True),
            TypesValidator(str),
        ),
        meta=MapValidator(TypesValidator(str), NumericValidator(max=10)),
    )


USER_OK: dict[str, t.Any] = dict(
    login="alice", tags=["a", "b"], pair=(1, "x"), meta={"k": 1}
)


def scenarios() -> list[tuple[str, t.Any, t.Any]]:
    user = user_validator()
    return [
        ("none", vp.none_validator, True),
        ("type", TypesValidator(float, int), "1"),
        ("values", ValuesSetValidator("a", "b"), "wrong"),
        ("size", SizeValidator(5), "123456"),
        ("size_range", SizeRangeValidator(min=5, max=10), [1]),
        ("regex", StringRegexValidator(r"^[a-z]{5}$"), "WRONG"),
        (
            "range",
            NumericValidator[float](min=1.0, is_min_included=True, max=10.0),
            10.0,
        ),
        ("conjunction", TypesValidator(str) & SizeValidator(3), "ab"),
        ("named", TypesValidator(int).named("number"), "x"),
        ("inverted", ~TypesValidator(int), 1),
        ("inverted named", (~TypesValidator(int)).named("number"), 1),
        ("any_of", TypesValidator(int) | SizeValidator(1), "ab"),
        (
            "any_of named",
            (TypesValidator(int) | SizeValidator(1) | reject).named("opt"),
            "ab",
        ),
        ("any_of function", TypesValidator(str) | check_even, 3),
        (
            "any_of in a dict",
            DictValidator(a=TypesValidator(int) | SizeValidator(1)),
            {"a": "xy"},
        ),
        (
            "any_of in a list in a dict",
            DictValidator(
                a=ListValidator(TypesValidator(int) | SizeValidator(1))
            ),
            {"a": [1, "xy"]},
        ),
        (
            "any_of of any_of",
            (TypesValidator(int) | SizeValidator(1))
            | (TypesValidator(float) | SizeValidator(2)),
            "abc",
        ),
        ("dict item", user, {**USER_OK, "login": "al"}),
        ("list item", user, {**USER_OK, "tags": ["a", "B"]}),
        ("tuple item", user, {**USER_OK, "pair": (-1, "x")}),
        ("map value", user, {**USER_OK, "meta": {"k": 99}}),
        ("map key", user, {**USER_OK, "meta": {1: 1}}),
        ("set item", SetValidator(vp.int_type_validator), {"x"}),
        ("list root", ListValidator(vp.int_type_validator), [1, 2, "x"]),
        (
            "structure itself",
            ListValidator(vp.int_type_validator, SizeValidator(2)),
            [1],
        ),
        ("missing key", DictValidator(a=vp.int_type_validator), {}),
        (
            "nesting",
            DictValidator(
                users=ListValidator(
                    DictValidator(
                        age=NumericValidator(min=0, is_min_included=True)
                    )
                )
            ),
            {"users": [{"age": 1}, {"age": -1}]},
        ),
        (
            "inversion in an item",
            DictValidator(a=~TypesValidator(int)),
            {"a": 1},
        ),
        ("function in a dict", DictValidator(a=check_even), {"a": 3}),
        ("function in a list", ListValidator(check_even), [2, 3]),
        ("function in a tuple", TupleValidator(check_even), (3,)),
        (
            "function in a map value",
            MapValidator(TypesValidator(str), check_even),
            {"k": 3},
        ),
        (
            "function in a map key",
            MapValidator(check_even, TypesValidator(str)),
            {3: "v"},
        ),
        ("function without args", DictValidator(a=raising_no_args), {"a": 1}),
        ("own error", DictValidator(a=raising_own), {"a": 1}),
        (
            "function in a conjunction",
            TypesValidator(int) & check_even,
            3,
        ),
        ("custom leaf", HelloWorldValidator(), 5),
        ("described leaf", DescribedValidator(), 5),
        (
            "custom leaf in a structure",
            DictValidator(a=ListValidator(HelloWorldValidator())),
            {"a": [1]},
        ),
    ]


class JsonReportBuilderTestCase(TestCase):
    def test_is_a_report_builder_and_an_error_visitor(self):
        builder = JsonReportBuilder()

        self.assertIsInstance(builder, ReportBuilder)
        self.assertIsInstance(builder, ErrorVisitor)


class SameDataAsViolationTestCase(TestCase):
    def test_every_scenario_gives_the_data_of_the_violation(self):
        for name, validator, value in scenarios():
            with self.subTest(name=name):
                err = error_of(validator, value)

                report = JsonReportBuilder().visit(err, source=validator)
                violation = ViolationBuilder().visit(err, source=validator)

                self.assertEqual(report, expected_dict(violation))

    def test_a_leaf_has_the_five_keys(self):
        report = report_of(TypesValidator(int), "x")

        self.assertEqual(
            report,
            {
                "code": "TYPE",
                "rule": "type",
                "message": "Value type is not one of enabled",
                "value_type": "str",
                "path": [],
            },
        )

    def test_an_item_failure_has_the_path_as_a_list(self):
        report = report_of(user_validator(), {**USER_OK, "tags": ["a", "B"]})

        self.assertEqual(report["path"], ["tags", 1])
        self.assertIsInstance(report["path"], list)

    def test_a_map_key_failure_keeps_the_marker(self):
        report = report_of(user_validator(), {**USER_OK, "meta": {1: 1}})

        self.assertEqual(report["path"], ["meta", 1, "<key>"])

    def test_a_missing_key_gives_the_key_in_the_path(self):
        report = report_of(DictValidator(a=vp.int_type_validator), {})

        self.assertEqual(report["code"], "DICT_MISSING_KEY")
        self.assertEqual(report["path"], ["a"])

    def test_the_source_and_the_value_of_visit_are_used(self):
        v = TypesValidator(int)

        report = JsonReportBuilder().visit(ValueError("odd"), source=v)

        self.assertEqual(report["code"], "FOREIGN")
        self.assertEqual(report["rule"], "type")
        self.assertEqual(report["message"], "odd")
        self.assertEqual(report["value_type"], "")
        self.assertEqual(report["path"], [])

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
                report = JsonReportBuilder().visit(err, source=v)
                self.assertEqual(
                    report,
                    expected_dict(ViolationBuilder().visit(err, source=v)),
                )
                self.assertEqual(report["code"], "FOREIGN")
                self.assertEqual(report["value_type"], "")

    def test_a_foreign_source_without_a_name_is_unknown(self):
        class Source:
            name = None

        report = JsonReportBuilder().visit_foreign(Source(), ValueError("x"), 1)

        self.assertEqual(report["rule"], "unknown")
        self.assertEqual(report["value_type"], "int")


class AlternativesTestCase(TestCase):
    def test_alternatives_are_absent_except_for_any_of(self):
        for name, validator, value in scenarios():
            report = report_of(validator, value)
            with self.subTest(name=name):
                if report["code"] == "ANY_OF":
                    self.assertIn("alternatives", report)
                    self.assertIsInstance(report["alternatives"], list)
                else:
                    self.assertNotIn("alternatives", report)

    def test_a_failed_any_of_lists_the_members_in_order(self):
        v = TypesValidator(int) | SizeValidator(1) | StringRegexValidator("z")

        report = report_of(v, "ab")

        self.assertEqual(report["code"], "ANY_OF")
        self.assertEqual(report["rule"], "any_of")
        self.assertEqual(
            [alt["code"] for alt in report["alternatives"]],
            ["TYPE", "SIZE", "REGEX"],
        )
        for alt in report["alternatives"]:
            self.assertNotIn("alternatives", alt)
            self.assertEqual(alt["path"], [])
            self.assertEqual(alt["value_type"], "str")

    def test_alternatives_nest(self):
        v = (TypesValidator(int) | SizeValidator(1)) | TypesValidator(float)

        report = report_of(v, "ab")

        self.assertEqual(report["code"], "ANY_OF")
        self.assertEqual(
            [alt["code"] for alt in report["alternatives"]],
            ["TYPE", "SIZE", "TYPE"],
        )


class JsonKeysTestCase(TestCase):
    def test_a_tuple_key_becomes_a_string(self):
        v = MapValidator(TypesValidator(tuple), NumericValidator(max=10))

        report = report_of(v, {(1, 2): 99})

        self.assertEqual(report["path"], ["(1, 2)"])

    def test_a_decimal_key_becomes_a_string(self):
        v = MapValidator(TypesValidator(Decimal), NumericValidator(max=10))

        report = report_of(v, {Decimal("1.5"): 99})

        self.assertEqual(report["path"], ["1.5"])

    def test_a_failed_map_key_that_is_a_tuple_keeps_the_marker(self):
        v = MapValidator(TypesValidator(str), NumericValidator(max=10))

        report = report_of(v, {(1, 2): 1})

        self.assertEqual(report["path"], ["(1, 2)", "<key>"])

    def test_str_and_int_keys_stay_as_they_are(self):
        v = DictValidator(a=ListValidator(vp.int_type_validator))

        report = report_of(v, {"a": [1, "x"]})

        self.assertEqual(report["path"], ["a", 1])
        self.assertIs(type(report["path"][0]), str)
        self.assertIs(type(report["path"][1]), int)

    def test_a_bool_or_an_enum_key_becomes_a_string(self):
        class Color(enum.IntEnum):
            RED = 1

        for key, expected in ((True, "True"), (Color.RED, str(Color.RED))):
            with self.subTest(key=key):
                v = MapValidator(
                    TypesValidator(type(key)), NumericValidator(max=10)
                )

                report = report_of(v, {key: 99})

                self.assertEqual(report["path"], [expected])
                self.assertIs(type(report["path"][0]), str)


class JsonReadyTestCase(TestCase):
    def test_a_report_survives_dumps_and_loads_unchanged(self):
        for name, validator, value in scenarios():
            with self.subTest(name=name):
                report = report_of(validator, value)
                self.assertEqual(json.loads(json.dumps(report)), report)

    def test_a_report_with_non_json_keys_survives_dumps_and_loads(self):
        v = MapValidator(TypesValidator(Decimal), NumericValidator(max=10))

        report = report_of(v, {Decimal("1.5"): 99})

        self.assertEqual(json.loads(json.dumps(report)), report)

    def test_a_report_has_the_shape_of_the_design(self):
        for name, validator, value in scenarios():
            with self.subTest(name=name):
                check_shape(self, report_of(validator, value))

    def test_only_plain_types_are_used(self):
        def walk(node: t.Any) -> None:
            self.assertIn(type(node), (dict, list, str, int))
            if isinstance(node, dict):
                for key, item in node.items():
                    self.assertIs(type(key), str)
                    walk(item)
            elif isinstance(node, list):
                for item in node:
                    walk(item)

        for name, validator, value in scenarios():
            with self.subTest(name=name):
                walk(report_of(validator, value))


class NoValueLeakTestCase(TestCase):
    def test_no_report_holds_the_checked_value(self):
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
                report = report_of(validator, value)
                self.assertNotIn("value", report)
                self.assertNotIn(SECRET, json.dumps(report))


class ViolationSchemaTestCase(TestCase):
    def test_it_is_an_object_with_the_required_names(self):
        schema = violation_schema()

        self.assertEqual(schema["type"], "object")
        self.assertEqual(
            set(schema["required"]),
            {"code", "rule", "message", "path", "value_type"},
        )
        self.assertNotIn("additionalProperties", schema)

    def test_the_strings_are_typed_as_strings(self):
        properties = violation_schema()["properties"]

        for name in STRING_KEYS:
            with self.subTest(name=name):
                self.assertEqual(properties[name]["type"], "string")

    def test_the_path_is_an_array_of_strings_and_integers(self):
        path = violation_schema()["properties"]["path"]

        self.assertEqual(path["type"], "array")
        self.assertEqual(path["items"]["type"], ["string", "integer"])

    def test_alternatives_are_an_array_of_refs_to_the_default(self):
        alternatives = violation_schema()["properties"]["alternatives"]

        self.assertEqual(alternatives["type"], "array")
        self.assertEqual(alternatives["items"], {"$ref": DEFAULT_REF})
        self.assertNotIn("alternatives", violation_schema()["required"])

    def test_the_ref_is_the_one_given(self):
        ref = "#/$defs/Problem"

        alternatives = violation_schema(ref)["properties"]["alternatives"]
        by_keyword = violation_schema(ref=ref)["properties"]["alternatives"]

        self.assertEqual(alternatives["items"], {"$ref": ref})
        self.assertEqual(by_keyword["items"], {"$ref": ref})

    def test_every_call_returns_a_new_equal_object(self):
        first = violation_schema()
        second = violation_schema()

        self.assertEqual(first, second)
        self.assertIsNot(first, second)
        self.assertIsNot(first["properties"], second["properties"])
        self.assertIsNot(first["required"], second["required"])
        first["properties"]["code"]["type"] = "changed"
        first["required"].append("extra")
        self.assertEqual(violation_schema(), second)

    def test_the_schema_goes_through_json(self):
        schema = violation_schema()

        self.assertEqual(json.loads(json.dumps(schema)), schema)

    def test_every_produced_key_is_a_property_of_the_schema(self):
        schema = violation_schema()
        produced: set[str] = set()
        always: t.Optional[set[str]] = None
        for name, validator, value in scenarios():
            report = report_of(validator, value)
            produced |= set(report)
            always = set(report) if always is None else always & set(report)

        self.assertEqual(produced, set(schema["properties"]))
        self.assertEqual(always, set(schema["required"]))
