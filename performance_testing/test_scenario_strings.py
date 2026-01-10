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

min_len = 4
max_len = 6
title_pattern = r"^[A-Z][a-z]+$"

validation_validator = vp.str_type_validator.clone()
validation_validator.conjoin(
    validation.SizeRangeValidator(min=min_len, max=max_len),
    validation.StringRegexValidator(pattern=title_pattern),
)


class PydanticModel(pydantic.BaseModel):
    value: str = pydantic.Field(
        min_length=min_len, max_length=max_len, pattern=title_pattern
    )


js_schema = {
    "type": "string",
    "minLength": min_len,
    "maxLength": max_len,
    "pattern": title_pattern,
}
jsonschema_validator = jsonschema.Draft202012Validator(js_schema)

fastjsonschema_validator = fastjsonschema.compile(js_schema)

cerberus_validator = cerberus.Validator(
    {
        "value": {
            "type": "string",
            "minlength": min_len,
            "maxlength": max_len,
            "regex": title_pattern,
        }
    }
)


class MarshmallowSchema(marshmallow.Schema):
    value = marshmallow.fields.Str(
        validate=(
            marshmallow.validate.Length(min=min_len, max=max_len),
            marshmallow.validate.Regexp(title_pattern),
        )
    )


voluptuous_validator = voluptuous.Schema(
    voluptuous.All(
        str,
        voluptuous.Length(min=min_len, max=max_len),
        voluptuous.Match(title_pattern),
    )
)

title_cre = re.compile(title_pattern)


class ScenarioOneTestCase(ComparisonBaseTestCase):

    @staticmethod
    def python_func_validator(value: t.Any):
        if not isinstance(value, str):
            raise ValueError("not a number", value)
        if not (min_len <= len(value) <= max_len):
            raise ValueError("Invalid value size", value)
        if not title_cre.match(value):
            raise ValueError("Value is not title case", value)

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
                "valid string",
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
                "invalid regex",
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
        self._run_validators(timings=self._valid_timings, value="Valid")

    def test_comparison_invalid_type_flow(self):
        self._run_validators(
            timings=self._invalid_type_timings, value=None, should_valid=False
        )

    def test_comparison_invalid_len_flow(self):
        self._run_validators(
            timings=self._invalid_len_timings,
            value="Invalid",
            should_valid=False,
        )

    def test_comparison_invalid_regex_flow(self):
        self._run_validators(
            timings=self._invalid_regex_timings,
            value="wRONG",
            should_valid=False,
        )
