"""Checking 'is value some string' validation performance."""

import re
import typing as t

import cerberus
import fastjsonschema
import jsonschema
import marshmallow.validate
import pydantic
import voluptuous

import validation
import validation.presets as vp
from performance_testing.helpers import ComparisonBaseTestCase, Timings

if t.TYPE_CHECKING:
    ...

min_len = 3
max_len = 5
title_pattern = r"^[A-Z][a-z]+$"


validation_validator = validation.ListValidator(
    item_validator=validation.DictValidator(
        name=vp.str_type_validator.clone()
        & validation.StringRegexValidator(pattern=r"[A-Z][a-z]+"),
        surname=vp.str_type_validator.clone()
        & validation.StringRegexValidator(pattern=r"[A-Z][a-z]+"),
        age=vp.int_type_validator.clone()
        & validation.NumericValidator(
            min=1,
            is_min_included=True,
            max=100,
            is_max_included=True,
        ),
    ),
    size_validator=validation.SizeRangeValidator(min=min_len, max=max_len),
)


class PydanticNestedModel(pydantic.BaseModel):
    name: str = pydantic.Field(pattern=title_pattern)
    surname: str = pydantic.Field(pattern=title_pattern)
    age: int = pydantic.Field(ge=1, le=100)


class PydanticModel(pydantic.BaseModel):
    value: list["PydanticNestedModel"] = pydantic.Field(
        min_length=min_len, max_length=max_len
    )


js_schema = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "name": {"type": "string", "pattern": title_pattern},
            "surname": {"type": "string", "pattern": title_pattern},
            "age": {"type": "integer", "minimum": 1, "maximum": 100},
        },
    },
    "minItems": min_len,
    "maxItems": max_len,
}
jsonschema_validator = jsonschema.Draft202012Validator(js_schema)

fastjsonschema_validator = fastjsonschema.compile(js_schema)

cerberus_validator = cerberus.Validator(
    {
        "value": {
            "type": "list",
            "schema": {
                "type": "dict",
                "schema": {
                    "name": {"type": "string", "regex": title_pattern},
                    "surname": {"type": "string", "regex": title_pattern},
                    "age": {"type": "integer", "min": 1, "max": 100},
                },
            },
            "minlength": min_len,
        }
    }
)


class MarshmallowNestedSchema(marshmallow.Schema):
    name = marshmallow.fields.Str(
        validate=marshmallow.validate.Regexp(title_pattern)
    )
    surname = marshmallow.fields.Str(
        validate=marshmallow.validate.Regexp(title_pattern)
    )
    age = marshmallow.fields.Int(
        validate=marshmallow.validate.Range(min=1, max=100)
    )


class MarshmallowSchema(marshmallow.Schema):
    value = marshmallow.fields.List(
        marshmallow.fields.Nested(MarshmallowNestedSchema),
        validate=marshmallow.validate.Length(min=min_len, max=max_len),
    )


voluptuous_validator = voluptuous.Schema(
    voluptuous.All(
        list,
        voluptuous.Length(min=min_len, max=max_len),
        [
            voluptuous.Schema(
                {
                    voluptuous.Required("name"): voluptuous.All(
                        str, voluptuous.Match(title_pattern)
                    ),
                    voluptuous.Required("surname"): voluptuous.All(
                        str, voluptuous.Match(title_pattern)
                    ),
                    voluptuous.Required("age"): voluptuous.All(
                        int, voluptuous.Range(min=1, max=100)
                    ),
                }
            )
        ],
    )
)

title_cre = re.compile(title_pattern)


class ScenarioOneTestCase(ComparisonBaseTestCase):

    @staticmethod
    def python_func_validator(value: t.Any):
        if not isinstance(value, list):
            raise ValueError("not a list", value)
        if not (min_len <= len(value) <= max_len):
            raise ValueError("Invalid value size", value)

        for item in value:
            if not isinstance(item, dict):
                raise ValueError("not a dict", item)

            name = item.get("name")
            if not isinstance(name, str):
                raise ValueError("not a string", name)
            if not title_cre.match(name):
                raise ValueError("Value is not title case", name)

            surname = item.get("surname")
            if not isinstance(surname, str):
                raise ValueError("not a string", surname)
            if not title_cre.match(surname):
                raise ValueError("Value is not title case", surname)

            age = item.get("age")
            if not isinstance(age, int):
                raise ValueError("not an int", age)
            if not (1 <= age <= 100):
                raise ValueError("Value is not in range", age)

    @staticmethod
    def validation_validator(value: t.Any):
        validation_validator(value)

    @staticmethod
    def pydantic_validator(value: t.Any):
        PydanticModel(value=value)

    @staticmethod
    def jsonschema_validator(value: t.Any):
        jsonschema_validator.validate(value)

    @staticmethod
    def fastjsonschema_validator(value: t.Any):
        fastjsonschema_validator(value)

    @staticmethod
    def cerberus_validator(value: t.Any):
        is_valid = cerberus_validator.validate({"value": value})
        if not is_valid:
            raise ValueError(
                "cerberus validation failed", cerberus_validator.errors
            )

    @staticmethod
    def marshmallow_validator(value: t.Any):
        errors = MarshmallowSchema().validate({"value": value})
        if errors:
            raise ValueError(errors["value"], value)

    @staticmethod
    def voluptuous_validator(value: t.Any):
        voluptuous_validator(value)

    _valid_timings: "Timings" = Timings()
    _invalid_type_timings: "Timings" = Timings()
    _invalid_len_timings: "Timings" = Timings()
    _invalid_regex_timings: "Timings" = Timings()

    @classmethod
    def render_report(cls) -> None:
        row_data = cls._valid_timings
        print(
            cls.row_tmpl.format(
                "valid list of dicts",
                row_data.no_validation_coef,
                1.0,
                row_data.validation_coef,
                row_data.pydantic_coef,
                row_data.jsonschema_coef,
                row_data.fastjsonschema_coef,
                row_data.cerberus_coef,
                row_data.marshmallow_coef,
                row_data.voluptuous_coef,
            )
        )
        row_data = cls._invalid_type_timings
        print(
            cls.row_tmpl.format(
                "invalid type",
                row_data.no_validation_coef,
                1.0,
                row_data.validation_coef,
                row_data.pydantic_coef,
                row_data.jsonschema_coef,
                row_data.fastjsonschema_coef,
                row_data.cerberus_coef,
                row_data.marshmallow_coef,
                row_data.voluptuous_coef,
            )
        )
        row_data = cls._invalid_len_timings
        print(
            cls.row_tmpl.format(
                "invalid length",
                row_data.no_validation_coef,
                1.0,
                row_data.validation_coef,
                row_data.pydantic_coef,
                row_data.jsonschema_coef,
                row_data.fastjsonschema_coef,
                row_data.cerberus_coef,
                row_data.marshmallow_coef,
                row_data.voluptuous_coef,
            )
        )
        row_data = cls._invalid_regex_timings
        print(
            cls.row_tmpl.format(
                "invalid last item",
                row_data.no_validation_coef,
                1.0,
                row_data.validation_coef,
                row_data.pydantic_coef,
                row_data.jsonschema_coef,
                row_data.fastjsonschema_coef,
                row_data.cerberus_coef,
                row_data.marshmallow_coef,
                row_data.voluptuous_coef,
            )
        )

    def test_comparison_valid_flow(self):
        value = [
            {"name": "John", "surname": "Smith", "age": 25},
            {"name": "Adam", "surname": "Smith", "age": 34},
            {"name": "John", "surname": "Doe", "age": 72},
            {"name": "Adam", "surname": "Doe", "age": 42},
        ]
        self._run_validators(timings=self._valid_timings, value=value)

    def test_comparison_invalid_type_flow(self):
        self._run_validators(
            timings=self._invalid_type_timings, value=None, should_valid=False
        )

    def test_comparison_invalid_len_flow(self):
        value = [
            {"name": "John", "surname": "Smith", "age": 25},
            {"name": "Adam", "surname": "Smith", "age": 34},
        ]
        self._run_validators(
            timings=self._invalid_len_timings,
            value=value,
            should_valid=False,
        )

    def test_comparison_invalid_item_flow(self):
        value = [
            {"name": "John", "surname": "Smith", "age": 25},
            {"name": "Adam", "surname": "Smith", "age": 34},
            {"name": "John", "surname": "Doe", "age": 72},
            {"name": "Adam", "surname": "Doe", "age": 123},  # last is invalid
        ]
        self._run_validators(
            timings=self._invalid_regex_timings,
            value=value,
            should_valid=False,
        )
