__all__ = (
    "NoneValidator",
    "TypesValidator",
    "ValuesSetValidator",
    "SizeValidator",
    "SizeRangeValidator",
)

import typing as t

from .base import BaseValueValidator

if t.TYPE_CHECKING:
    ...


class NoneValidator(BaseValueValidator):
    rule_name = "none"

    def validate(self, value: t.Any):
        if value is not None:
            self.fail(value, "Value is not None")


class TypesValidator(BaseValueValidator):
    rule_name = "type"

    def __init__(self, *args: type):
        self._expected_types = args

    def validate(self, value: t.Any):
        if not isinstance(value, self._expected_types):
            self.fail(value, "Value type is not one of enabled")


ValueSetTypeVar = t.TypeVar("ValueSetTypeVar")


class ValuesSetValidator(BaseValueValidator, t.Generic[ValueSetTypeVar]):
    rule_name = "values"

    def __init__(self, *args: ValueSetTypeVar):
        self._values = args

    def validate(self, value: t.Any):
        if value not in self._values:
            self.fail(value, "Value is not one of enabled")


class SizeValidator(BaseValueValidator):
    rule_name = "size"

    def __init__(self, size: int):
        assert size >= 0, "min must be non-negative"
        self._size = size

    def validate(self, value: t.Any):
        if len(value) != self._size:
            self.fail(value, f"Invalid value size, expected {self._size}")


class SizeRangeValidator(BaseValueValidator):
    rule_name = "size_range"

    def __init__(self, max: int, min: int = 0):
        assert max >= 0, "max must be non-negative"
        assert min >= 0, "min must be non-negative"
        assert min <= max, "min > max"
        self._min_size = min
        self._max_size = max

    def validate(self, value: t.Any):
        if not (self._min_size <= len(value) <= self._max_size):
            self.fail(
                value,
                "Value size is not in range "
                f"{self._min_size}..{self._max_size}",
            )
