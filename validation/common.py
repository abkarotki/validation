__all__ = (
    "NoneValidator",
    "TypesValidator",
    "ValuesSetValidator",
    "SizeValidator",
    "SizeRangeValidator",
)

import logging
import typing as t

from .base import BaseValueValidator

if t.TYPE_CHECKING:
    ...


logger = logging.getLogger(__name__)
ValueTypeVar = t.TypeVar("ValueTypeVar")
SizedValueTypeVar = t.TypeVar("SizedValueTypeVar", bound=t.Sized)


class NoneValidator(BaseValueValidator[None]):
    def validate(self, value: ValueTypeVar) -> bool:
        return value is None

    def get_error_message(self, value: ValueTypeVar) -> str:
        return "Value is not None"

    def get_inverted_error_message(self, value: ValueTypeVar) -> str:
        return "Value is None"


class TypesValidator(BaseValueValidator[ValueTypeVar], t.Generic[ValueTypeVar]):
    def __init__(self, *args: type):
        self._expected = args

    def validate(self, value: ValueTypeVar):
        return isinstance(value, self._expected)

    def get_error_message(self, value: ValueTypeVar):
        expected_types = ", ".join(
            map(lambda cls: cls.__name__, self._expected)
        )
        return f"Type of value is not one of {expected_types}"

    def get_inverted_error_message(self, value: ValueTypeVar):
        expected_types = ", ".join(
            map(lambda cls: cls.__name__, self._expected)
        )
        return f"Type of value is one of {expected_types}"


class ValuesSetValidator(
    BaseValueValidator[ValueTypeVar], t.Generic[ValueTypeVar]
):
    def __init__(self, *args: ValueTypeVar):
        self._values = args

    def validate(self, value: ValueTypeVar) -> bool:
        return value in self._values

    def get_error_message(self, value: ValueTypeVar) -> str:
        return f"Value is not in {self._values}"

    def get_inverted_error_message(self, value: ValueTypeVar) -> str:
        return f"Value is in {self._values}"


class SizeValidator(
    BaseValueValidator[SizedValueTypeVar], t.Generic[SizedValueTypeVar]
):
    def __init__(self, size: int):
        assert size >= 0, "Size must be non-negative"
        self._size = size

    def validate(self, value: SizedValueTypeVar) -> bool:
        return len(value) == self._size

    def get_error_message(self, value: SizedValueTypeVar) -> str:
        return f"Size of value is not {self._size}"

    def get_inverted_error_message(self, value: SizedValueTypeVar) -> str:
        return f"Size of value is {self._size}"


class SizeRangeValidator(
    BaseValueValidator[SizedValueTypeVar], t.Generic[SizedValueTypeVar]
):
    def __init__(self, max_size: int, min_size: int = 0):
        assert min_size >= 0, "Min size must be non-negative"
        assert max_size >= 0, "Max size must be non-negative"
        assert min_size < max_size, "Min size > max size"
        self._min_size = min_size
        self._max_size = max_size

    def validate(self, value: SizedValueTypeVar) -> bool:
        """Validates value is within a configured numeric range"""
        return self._min_size <= len(value) <= self._max_size

    def get_error_message(self, value: SizedValueTypeVar) -> str:
        return f"Size of value is not in [{self._min_size}, {self._max_size}]"

    def get_inverted_error_message(self, value: SizedValueTypeVar) -> str:
        return f"Size of value is in [{self._min_size}, {self._max_size}]"
