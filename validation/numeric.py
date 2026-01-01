__all__ = ("NumericValidator",)

import logging
import typing as t

from .base import BaseValueValidator

if t.TYPE_CHECKING:
    from decimal import Decimal


logger = logging.getLogger(__name__)
NumericType = t.Union[int, float, "Decimal"]


class NumericValidator(BaseValueValidator[NumericType]):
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
