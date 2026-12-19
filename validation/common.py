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


class NoneValidator(BaseValueValidator[t.Any]):
    ERR_CODE = "NONE"

    def validate(self, value: t.Any):
        if value is not None:
            raise ValueError(self.ERR_CODE, self, value)

    def describe(self, err: ValueError) -> str:
        return "Value is not None"


class TypesValidator(BaseValueValidator[t.Any]):
    ERR_CODE = "TYPE"

    def __init__(self, *args: type):
        self._expected_types = args

    def validate(self, value: t.Any):
        if not isinstance(value, self._expected_types):
            raise ValueError(self.ERR_CODE, self, value, self._expected_types)

    def describe(self, err: ValueError) -> str:
        return "Value type is not one of enabled"


ValueSetTypeVar = t.TypeVar("ValueSetTypeVar")


class ValuesSetValidator(
    BaseValueValidator[ValueSetTypeVar], t.Generic[ValueSetTypeVar]
):
    ERR_CODE = "VALUES"

    def __init__(self, *args: ValueSetTypeVar):
        self._values = args

    def validate(self, value: ValueSetTypeVar):
        if value not in self._values:
            raise ValueError(self.ERR_CODE, self, value, self._values)

    def describe(self, err: ValueError) -> str:
        return "Value is not one of enabled"


class SizeValidator(BaseValueValidator[t.Sized]):
    ERR_CODE = "SIZE"

    def __init__(self, size: int):
        assert size >= 0, "min must be non-negative"
        self._size = size

    def validate(self, value: t.Sized):
        if len(value) != self._size:
            raise ValueError(self.ERR_CODE, self, value, self._size)

    def describe(self, err: ValueError) -> str:
        return f"Invalid value size, expected {self._size}"


class SizeRangeValidator(BaseValueValidator[t.Sized]):
    ERR_CODE = "SIZE_RANGE"

    def __init__(self, max: int, min: int = 0):
        assert max >= 0, "max must be non-negative"
        assert min >= 0, "min must be non-negative"
        assert min <= max, "min > max"
        self._min_size = min
        self._max_size = max

    def validate(self, value: t.Sized):
        if not (self._min_size <= len(value) <= self._max_size):
            raise ValueError(
                self.ERR_CODE, self, value, self._min_size, self._max_size
            )

    def describe(self, err: ValueError) -> str:
        return f"Value size is not in range {self._min_size}..{self._max_size}"
