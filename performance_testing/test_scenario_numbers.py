"""Checking 'is value a number (int or float)' validation performance."""

import typing as t

import cerberus
import fastjsonschema
import jsonschema
import marshmallow.validate
import pydantic
import voluptuous

import validation
from performance_testing.helpers import ComparisonBaseTestCase, Timings

if t.TYPE_CHECKING:
    ...


validation_validator = validation.TypesValidator(int, float)

pydantic_validator = pydantic.TypeAdapter(
    int | float, config=pydantic.ConfigDict(strict=True)
)

jsonschema_validator = jsonschema.Draft202012Validator({"type": "number"})

fastjsonschema_validator = fastjsonschema.compile({"type": "number"})

cerberus_validator = cerberus.Validator({"value": {"type": "number"}})


class MarshmallowSchema(marshmallow.Schema):
    value = marshmallow.fields.Float()


# a schema is built once, like every other validator here
marshmallow_schema = MarshmallowSchema()


voluptuous_validator = voluptuous.Schema(voluptuous.Any(int, float))


class ScenarioOneTestCase(ComparisonBaseTestCase):

    @staticmethod
    def python_func_validator(value: t.Any):
        if not isinstance(value, (int, float)):
            raise ValueError("not a number", value)

    @staticmethod
    def validation_validator(value: t.Any):
        validation_validator(value)

    @staticmethod
    def pydantic_validator(value: t.Any):
        pydantic_validator.validate_python(value)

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
        errors = marshmallow_schema.validate({"value": value})
        if errors:
            raise ValueError(errors["value"], value)

    @staticmethod
    def voluptuous_validator(value: t.Any):
        voluptuous_validator(value)

    _valid_int_timings: "Timings" = Timings()
    _valid_float_timings: "Timings" = Timings()
    _invalid_timings: "Timings" = Timings()

    @classmethod
    def report_rows(cls) -> tuple[tuple[str, "Timings"], ...]:
        return (
            ("valid int", cls._valid_int_timings),
            ("valid float", cls._valid_float_timings),
            ("invalid type", cls._invalid_timings),
        )

    def test_comparison_valid_int_flow(self):
        self._run_validators(timings=self._valid_int_timings, value=12)

    def test_comparison_valid_float_flow(self):
        self._run_validators(timings=self._valid_float_timings, value=12.34)

    def test_comparison_invalid_flow(self):
        self._run_validators(
            timings=self._invalid_timings, value="wrong", should_valid=False
        )
