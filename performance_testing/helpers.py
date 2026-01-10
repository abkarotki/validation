__all__ = (
    "Timings",
    "ComparisonBaseTestCase",
)

import time
import typing as t
from dataclasses import dataclass
from unittest import TestCase

import jsonschema
import marshmallow
import pydantic
import voluptuous

if t.TYPE_CHECKING:
    ...


@dataclass(slots=True, kw_only=True)
class Timings:
    no_validation_time_ns: int = 0
    python_func_time_ns: int = 0
    validation_time_ns: int = 0
    pydantic_time_ns: int = 0
    jsonschema_time_ns: int = 0
    fastjsonschema_time_ns: int = 0
    cerberus_time_ns: int = 0
    marshmallow_time_ns: int = 0
    voluptuous_time_ns: int = 0

    @property
    def no_validation_coef(self) -> float:
        return self.no_validation_time_ns / self.python_func_time_ns

    @property
    def validation_coef(self) -> float:
        return self.validation_time_ns / self.python_func_time_ns

    @property
    def pydantic_coef(self) -> float:
        return self.pydantic_time_ns / self.python_func_time_ns

    @property
    def jsonschema_coef(self) -> float:
        return self.jsonschema_time_ns / self.python_func_time_ns

    @property
    def fastjsonschema_coef(self) -> float:
        return self.fastjsonschema_time_ns / self.python_func_time_ns

    @property
    def cerberus_coef(self) -> float:
        return self.cerberus_time_ns / self.python_func_time_ns

    @property
    def marshmallow_coef(self) -> float:
        return self.marshmallow_time_ns / self.python_func_time_ns

    @property
    def voluptuous_coef(self) -> float:
        return self.voluptuous_time_ns / self.python_func_time_ns


class ComparisonBaseTestCase(TestCase):
    RETRIES_NUMBER: int = 10_000
    timings_cls: type["Timings"] = Timings

    row_separator: str = "*" * 146
    row_header_tmpl: str = (
        "|{:>21} |{:>14} |{:>12} |{:>11} |{:>9} |{:>11} |{:>15} |{:>9} |{:>12} "
        "|{:>11} |"
    )
    headers: tuple[str, ...] = (
        "scenario name",
        "no validation",
        "python func",
        "validation",
        "pydantic",
        "jsonschema",
        "fastjsonschema",
        "cerberus",
        "marshmallow",
        "voluptuous",
    )
    row_tmpl: str = (
        "|{:>21} |{:>14.3f} |{:>12.3f} |{:>11.3f} |{:>9.3f} |{:>11.3f} |{:>15.3f} "
        "|{:>9.3f} |{:>12.3f} |{:>11.3f} |"
    )

    @classmethod
    def tearDownClass(cls) -> None:
        print()
        print(cls.row_separator)
        print(cls.row_header_tmpl.format(*cls.headers))
        print(cls.row_separator)
        cls.render_report()
        print(cls.row_separator)
        print()

    @classmethod
    def render_report(cls): ...

    @staticmethod
    def no_validation_validator(value: t.Any): ...

    @staticmethod
    def python_func_validator(value: t.Any):
        raise NotImplementedError("python func validator")

    @staticmethod
    def validation_validator(value: t.Any):
        raise NotImplementedError("validation validator")

    @staticmethod
    def pydantic_validator(value: t.Any):
        raise NotImplementedError("pydantic validator")

    @staticmethod
    def jsonschema_validator(value: t.Any):
        raise NotImplementedError("jsonschema validator")

    @staticmethod
    def fastjsonschema_validator(value: t.Any):
        raise NotImplementedError("fastjsonschema validator")

    @staticmethod
    def cerberus_validator(value: t.Any):
        raise NotImplementedError("cerberus validator")

    @staticmethod
    def marshmallow_validator(value: t.Any):
        raise NotImplementedError("marshmallow validator")

    @staticmethod
    def voluptuous_validator(value: t.Any):
        raise NotImplementedError("voluptuous validator")

    def _run_validators(
        self, timings: "Timings", value: t.Any, should_valid: bool = True
    ):
        for i in range(self.RETRIES_NUMBER):
            delay, _ = self._run_validator(self.no_validation_validator, value)
            timings.no_validation_time_ns += delay

            delay, is_valid = self._run_validator(
                self.python_func_validator, value
            )
            assert (
                is_valid == should_valid
            ), f"{self.python_func_validator} fails"
            timings.python_func_time_ns += delay

            delay, is_valid = self._run_validator(
                self.validation_validator, value
            )
            assert (
                is_valid == should_valid
            ), f"{self.validation_validator} fails"
            timings.validation_time_ns += delay

            delay, is_valid = self._run_validator(
                self.pydantic_validator, value
            )
            assert is_valid == should_valid, f"{self.pydantic_validator} fails"
            timings.pydantic_time_ns += delay

            delay, is_valid = self._run_validator(
                self.jsonschema_validator, value
            )
            assert (
                is_valid == should_valid
            ), f"{self.jsonschema_validator} fails"
            timings.jsonschema_time_ns += delay

            delay, is_valid = self._run_validator(
                self.fastjsonschema_validator, value
            )
            assert (
                is_valid == should_valid
            ), f"{self.fastjsonschema_validator} fails"
            timings.fastjsonschema_time_ns += delay

            delay, is_valid = self._run_validator(
                self.cerberus_validator, value
            )
            assert is_valid == should_valid, f"{self.cerberus_validator} fails"
            timings.cerberus_time_ns += delay

            delay, is_valid = self._run_validator(
                self.marshmallow_validator, value
            )
            assert (
                is_valid == should_valid
            ), f"{self.marshmallow_validator} fails"
            timings.marshmallow_time_ns += delay

            delay, is_valid = self._run_validator(
                self.voluptuous_validator, value
            )
            assert (
                is_valid == should_valid
            ), f"{self.voluptuous_validator} fails"
            timings.voluptuous_time_ns += delay

    def _run_validator(
        self, validator: t.Callable[[t.Any], None], value: t.Any
    ) -> tuple[int, bool]:
        started_at = time.time_ns()
        try:
            validator(value)
        except (
            ValueError,
            pydantic.ValidationError,
            jsonschema.ValidationError,
            marshmallow.ValidationError,
            voluptuous.Invalid,
        ):
            return time.time_ns() - started_at, False
        return time.time_ns() - started_at, True
