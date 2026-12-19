"""The measuring harness of the comparison.

A validator is timed in batches: one pair of clock reads wraps a whole batch
of calls, so the cost of the clock is spread over the batch instead of being
paid (and counted) on every call. Every library gets the same loop. The
loop itself (the iteration, the call of an empty function, the ``try``) is
measured as the ``no validation`` column and subtracted from the others, so a
coefficient is the cost of a check alone divided by the cost of the plain
Python function alone; less is better, ``python func`` is 1.000.

The batches of the libraries are interleaved round after round and the best
(the fastest) batch of every library is kept, so that a pause of the machine
or of the garbage collector does not land in the numbers. The collector is
off while a scenario row runs.
"""

__all__ = (
    "Timings",
    "ComparisonBaseTestCase",
)

import gc
import itertools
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
    """Nanoseconds of one call of each validator (the best batch)."""

    no_validation_time_ns: float = 0
    python_func_time_ns: float = 0
    validation_time_ns: float = 0
    pydantic_time_ns: float = 0
    jsonschema_time_ns: float = 0
    fastjsonschema_time_ns: float = 0
    cerberus_time_ns: float = 0
    marshmallow_time_ns: float = 0
    voluptuous_time_ns: float = 0

    @property
    def no_validation_coef(self) -> float:
        """The overhead of the loop itself, not subtracted: for information."""
        return self.no_validation_time_ns / self.python_func_time_ns

    def _coef(self, time_ns: float) -> float:
        base = self.no_validation_time_ns
        return (time_ns - base) / (self.python_func_time_ns - base)

    @property
    def python_func_coef(self) -> float:
        return 1.0

    def ns(self, name: str) -> float:
        """The cost of one call in nanoseconds, the loop subtracted.

        ``no_validation`` is the loop itself, the one that is subtracted.
        """
        time_ns = getattr(self, f"{name}_time_ns")
        if name == "no_validation":
            return time_ns
        return time_ns - self.no_validation_time_ns

    @property
    def validation_coef(self) -> float:
        return self._coef(self.validation_time_ns)

    @property
    def pydantic_coef(self) -> float:
        return self._coef(self.pydantic_time_ns)

    @property
    def jsonschema_coef(self) -> float:
        return self._coef(self.jsonschema_time_ns)

    @property
    def fastjsonschema_coef(self) -> float:
        return self._coef(self.fastjsonschema_time_ns)

    @property
    def cerberus_coef(self) -> float:
        return self._coef(self.cerberus_time_ns)

    @property
    def marshmallow_coef(self) -> float:
        return self._coef(self.marshmallow_time_ns)

    @property
    def voluptuous_coef(self) -> float:
        return self._coef(self.voluptuous_time_ns)


_INVALID_ERRORS = (
    ValueError,
    pydantic.ValidationError,
    jsonschema.ValidationError,
    marshmallow.ValidationError,
    voluptuous.Invalid,
)


class ComparisonBaseTestCase(TestCase):
    BATCH_SIZE: int = 2_000
    ROUNDS: int = 7
    WARMUP_SIZE: int = 500
    timings_cls: type["Timings"] = Timings

    names: tuple[str, ...] = (
        "no_validation",
        "python_func",
        "validation",
        "pydantic",
        "jsonschema",
        "fastjsonschema",
        "cerberus",
        "marshmallow",
        "voluptuous",
    )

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

    row_ns_tmpl: str = (
        "|{:>21} |{:>14.0f} |{:>12.0f} |{:>11.0f} |{:>9.0f} |{:>11.0f} "
        "|{:>15.0f} |{:>9.0f} |{:>12.0f} |{:>11.0f} |"
    )

    @classmethod
    def tearDownClass(cls) -> None:
        print()
        print("Ratio to the plain Python function, less is better:")
        print(cls.row_separator)
        print(cls.row_header_tmpl.format(*cls.headers))
        print(cls.row_separator)
        cls.render_report()
        print(cls.row_separator)
        print()
        print("Nanoseconds per call, the loop subtracted:")
        print(cls.row_separator)
        print(cls.row_header_tmpl.format(*cls.headers))
        print(cls.row_separator)
        cls.render_report_ns()
        print(cls.row_separator)
        print()

    @classmethod
    def report_rows(cls) -> tuple[tuple[str, "Timings"], ...]:
        """The rows of the report: a title and the timings of a scenario."""
        return ()

    @classmethod
    def render_report(cls) -> None:
        for title, timings in cls.report_rows():
            print(
                cls.row_tmpl.format(
                    title,
                    *(getattr(timings, f"{n}_coef") for n in cls.names),
                )
            )

    @classmethod
    def render_report_ns(cls) -> None:
        for title, timings in cls.report_rows():
            print(
                cls.row_ns_tmpl.format(
                    title, *(timings.ns(n) for n in cls.names)
                )
            )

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
        validators = {
            name: getattr(self, f"{name}_validator") for name in self.names
        }

        # The verdicts are checked once, outside of the timing: a library
        # that disagrees with the others measures another task.
        for name, validator in validators.items():
            if name == "no_validation":
                continue
            assert (
                self._is_valid(validator, value) == should_valid
            ), f"{name} validator fails"

        best = dict.fromkeys(self.names, float("inf"))
        gc_was_enabled = gc.isenabled()
        gc.collect()
        gc.disable()
        try:
            for validator in validators.values():
                self._run_batch(validator, value, self.WARMUP_SIZE)
            for round_number in range(self.ROUNDS):
                # rotate the order so no library is always first or last
                order = self.names[round_number % len(self.names) :]
                order += self.names[: round_number % len(self.names)]
                for name in order:
                    elapsed = self._run_batch(
                        validators[name], value, self.BATCH_SIZE
                    )
                    best[name] = min(best[name], elapsed)
        finally:
            if gc_was_enabled:
                gc.enable()

        for name, best_ns in best.items():
            setattr(timings, f"{name}_time_ns", best_ns / self.BATCH_SIZE)

    @staticmethod
    def _run_batch(
        validator: t.Callable[[t.Any], None], value: t.Any, size: int
    ) -> int:
        """Nanoseconds of ``size`` calls, errors caught like in real use."""
        started_at = time.perf_counter_ns()
        for _ in itertools.repeat(None, size):
            try:
                validator(value)
            except _INVALID_ERRORS:
                pass
        return time.perf_counter_ns() - started_at

    @staticmethod
    def _is_valid(validator: t.Callable[[t.Any], None], value: t.Any) -> bool:
        try:
            validator(value)
        except _INVALID_ERRORS:
            return False
        return True
