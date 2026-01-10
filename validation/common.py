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

    def validate(self, value: t.Any):
        if value is not None:
            raise ValueError("Value is not None", self, value)


class TypesValidator(BaseValueValidator):
    def __init__(self, *args: type):
        self._expected_types = args

    def validate(self, value: t.Any):
        if not isinstance(value, self._expected_types):
            raise ValueError(
                "Value type is not one of enabled",
                self,
                value,
                self._expected_types,
            )


ValueSetTypeVar = t.TypeVar("ValueSetTypeVar")


class ValuesSetValidator(BaseValueValidator, t.Generic[ValueSetTypeVar]):
    def __init__(self, *args: ValueSetTypeVar):
        self._values = args

    def validate(self, value: t.Any):
        if value not in self._values:
            raise ValueError(
                "Value is not one of enabled", self, value, self._values
            )


class SizeValidator(BaseValueValidator):
    def __init__(self, size: int):
        assert size >= 0, "min must be non-negative"
        self._size = size

    def validate(self, value: t.Any):
        if len(value) != self._size:
            raise ValueError("Invalid value size", self, value, self._size)


class SizeRangeValidator(BaseValueValidator):
    def __init__(self, max: int, min: int = 0):
        assert max >= 0, "max must be non-negative"
        assert min >= 0, "min must be non-negative"
        assert min <= max, "min > max"
        self._min_size = min
        self._max_size = max

    def validate(self, value: t.Any):
        if not (self._min_size <= len(value) <= self._max_size):
            raise ValueError(
                "Value size is not in range",
                self,
                value,
                self._min_size,
                self._max_size,
            )
