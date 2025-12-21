__all__ = (
    "NoneValidator",
    "TypesValidator",
    "ValuesSetValidator",
    "NumericValidator",
    "StringLenValidator",
    "StringRegexValidator",
)

import logging
import re
import typing as t

from .base import BaseValidator

if t.TYPE_CHECKING:
    from decimal import Decimal


logger = logging.getLogger(__name__)
ValueTypeVar = t.TypeVar("ValueTypeVar")
NumericType = t.Union[int, float, "Decimal"]


class NoneValidator(BaseValidator[None]):
    def validate(self, value: ValueTypeVar) -> bool:
        return value is None

    def get_error_message(self, value: ValueTypeVar) -> str:
        return "Value is not None"

    def get_inverted_error_message(self, value: ValueTypeVar) -> str:
        return "Value is None"


class TypesValidator(BaseValidator[ValueTypeVar], t.Generic[ValueTypeVar]):
    def __init__(self, *args: type):
        self._expected = args

    def validate(self, value: ValueTypeVar):
        return isinstance(value, self._expected)

    def get_error_message(self, value: ValueTypeVar):
        expected_types = ", ".join(
            map(lambda cls: cls.__name__, self._expected)
        )
        return f"Type of the value is not one of {expected_types}"

    def get_inverted_error_message(self, value: ValueTypeVar):
        expected_types = ", ".join(
            map(lambda cls: cls.__name__, self._expected)
        )
        return f"Type of the value is one of {expected_types}"


class ValuesSetValidator(BaseValidator[ValueTypeVar], t.Generic[ValueTypeVar]):
    def __init__(self, *args: ValueTypeVar):
        self._values = args

    def validate(self, value: ValueTypeVar) -> bool:
        return value in self._values

    def get_error_message(self, value: ValueTypeVar) -> str:
        return f"Value is not in {self._values}"

    def get_inverted_error_message(self, value: ValueTypeVar) -> str:
        return f"Value is in {self._values}"


class NumericValidator(BaseValidator[NumericType]):
    def __init__(
        self,
        min_value: t.Optional[NumericType] = None,
        is_min_value_included: bool = False,
        max_value: t.Optional[NumericType] = None,
        is_max_value_included: bool = False,
    ):
        assert (
            min_value is not None or max_value is not None
        ), "min_value and max_value are not defined"
        if min_value is not None and max_value is not None:
            assert min_value <= max_value, "min_value > max_value"

        self._min_value = min_value
        self._is_min_value_included = is_min_value_included
        self._max_value = max_value
        self._is_max_value_included = is_max_value_included

    def _get_left_bracket(self) -> str:
        if self._min_value is None:
            return "("
        return "[" if self._is_min_value_included else "("

    def _get_right_bracket(self) -> str:
        if self._max_value is None:
            return ")"
        return "]" if self._is_max_value_included else ")"

    def validate(self, value: NumericType) -> bool:
        """Validates value is within a configured numeric range"""
        if self._min_value is not None:
            if self._is_min_value_included:
                if value < self._min_value:
                    return False
            else:
                if value <= self._min_value:
                    return False

        if self._max_value is not None:
            if self._is_max_value_included:
                if value > self._max_value:
                    return False
            else:
                if value >= self._max_value:
                    return False

        return True

    def get_error_message(self, value: NumericType) -> str:
        left_bracket = self._get_left_bracket()
        right_bracket = self._get_right_bracket()
        return (
            f"Value is not in {left_bracket}{self._min_value}, "
            f"{self._max_value}{right_bracket}"
        )

    def get_inverted_error_message(self, value: NumericType) -> str:
        left_bracket = self._get_left_bracket()
        right_bracket = self._get_right_bracket()
        return (
            f"Value is in {left_bracket}{self._min_value}, "
            f"{self._max_value}{right_bracket}"
        )


class StringLenValidator(BaseValidator[str]):
    def __init__(self, max_len: int, min_len: int = 0):
        assert max_len >= 0, "max_len must be non-negative"
        assert min_len >= 0, "min_len must be non-negative"
        assert min_len <= max_len, "min_len > max_len"
        self._min_len = min_len
        self._max_len = max_len

    def validate(self, value: str) -> bool:
        """Validates value is within a configured numeric range"""
        return self._min_len <= len(value) <= self._max_len

    def get_error_message(self, value: str) -> str:
        return f"String length is not in [{self._min_len}, {self._max_len}]"

    def get_inverted_error_message(self, value: str) -> str:
        return f"String length is in [{self._min_len}, {self._max_len}]"


class StringRegexValidator(BaseValidator[str]):
    def __init__(self, pattern: str):
        self._cre = re.compile(pattern)

    def validate(self, value: str) -> bool:
        return self._cre.match(value) is not None

    def get_error_message(self, value: str) -> str:
        return f"Value does not match the regex pattern {self._cre.pattern}"

    def get_inverted_error_message(self, value: str) -> str:
        return f"Value matches the regex pattern {self._cre.pattern}"
