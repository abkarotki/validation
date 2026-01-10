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

pydantic_validator = pydantic.TypeAdapter(t.Annotated[int | float, None])

jsonschema_validator = jsonschema.Draft202012Validator({"type": "number"})

fastjsonschema_validator = fastjsonschema.compile({"type": "number"})

cerberus_validator = cerberus.Validator({"value": {"type": "number"}})


class MarshmallowSchema(marshmallow.Schema):
    value = marshmallow.fields.Float()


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
        errors = MarshmallowSchema().validate({"value": value})
        if errors:
            raise ValueError(errors["value"], value)

    @staticmethod
    def voluptuous_validator(value: t.Any):
        voluptuous_validator(value)

    _valid_int_timings: "Timings" = Timings()
    _valid_float_timings: "Timings" = Timings()
    _invalid_timings: "Timings" = Timings()

    @classmethod
    def render_report(cls) -> None:
        row_data = cls._valid_int_timings
        print(
            cls.row_tmpl.format(
                "valid int",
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
        row_data = cls._valid_float_timings
        print(
            cls.row_tmpl.format(
                "valid float",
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
        row_data = cls._invalid_timings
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

    def test_comparison_valid_int_flow(self):
        self._run_validators(timings=self._valid_int_timings, value=12)

    def test_comparison_valid_float_flow(self):
        self._run_validators(timings=self._valid_float_timings, value=12.34)

    def test_comparison_invalid_flow(self):
        self._run_validators(
            timings=self._invalid_timings, value="wrong", should_valid=False
        )
