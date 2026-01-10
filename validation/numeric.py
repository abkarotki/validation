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
        min: t.Optional[NumericTypeVar] = None,
        is_min_included: bool = False,
        max: t.Optional[NumericTypeVar] = None,
        is_max_included: bool = False,
    ):
        assert min is not None or max is not None, "min and max are not defined"
        if min is not None and max is not None:
            assert min <= max, "min > max"  # type: ignore

        self._min = min
        self._is_min_included = is_min_included
        self._max = max
        self._is_max_included = is_max_included

    def validate(self, value: t.Any):
        """Validates value is within a configured numeric range"""
        if self._min is not None:
            if self._is_min_included:
                if value < self._min:
                    self.raise_error(value)
            else:
                if value <= self._min:
                    self.raise_error(value)

        if self._max is not None:
            if self._is_max_included:
                if value > self._max:
                    self.raise_error(value)
            else:
                if value >= self._max:
                    self.raise_error(value)

    def raise_error(self, value: t.Any):
        raise ValueError(
            "Value is not in range",
            self,
            value,
            self._min,
            self._is_min_included,
            self._max,
            self._is_max_included,
        )
