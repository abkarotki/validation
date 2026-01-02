__all__ = ("NumericValidator",)

import typing as t

from .base import BaseValueValidator

if t.TYPE_CHECKING:
    from decimal import Decimal  # noqa: F401


NumericTypeVar = t.TypeVar(
    "NumericTypeVar", bound=t.Union[int, float, "Decimal"]
)


class NumericValidator(BaseValueValidator, t.Generic[NumericTypeVar]):
    def __init__(
        self,
        min_value: t.Optional[NumericTypeVar] = None,
        is_min_value_included: bool = False,
        max_value: t.Optional[NumericTypeVar] = None,
        is_max_value_included: bool = False,
    ):
        assert (
            min_value is not None or max_value is not None
        ), "min_value and max_value are not defined"
        if min_value is not None and max_value is not None:
            assert min_value <= max_value, "min_value > max_value"  # type: ignore

        self._min_value = min_value
        self._is_min_value_included = is_min_value_included
        self._max_value = max_value
        self._is_max_value_included = is_max_value_included

    def validate(self, value: t.Any):
        """Validates value is within a configured numeric range"""
        if self._min_value is not None:
            if self._is_min_value_included:
                if value < self._min_value:
                    self.raise_error(value)
            else:
                if value <= self._min_value:
                    self.raise_error(value)

        if self._max_value is not None:
            if self._is_max_value_included:
                if value > self._max_value:
                    self.raise_error(value)
            else:
                if value >= self._max_value:
                    self.raise_error(value)

    def raise_error(self, value: t.Any):
        raise ValueError(
            "Value is not in range",
            self,
            value,
            self._min_value,
            self._is_min_value_included,
            self._max_value,
            self._is_max_value_included,
        )
