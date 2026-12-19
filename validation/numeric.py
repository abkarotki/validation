__all__ = ("NumericValidator",)

import typing as t

from .base import BaseValueValidator

if t.TYPE_CHECKING:
    from decimal import Decimal  # noqa: F401


NumericTypeVar = t.TypeVar(
    "NumericTypeVar", bound=t.Union[int, float, "Decimal"]
)


class NumericValidator(
    BaseValueValidator[NumericTypeVar], t.Generic[NumericTypeVar]
):
    ERR_CODE = "RANGE"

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

    def validate(self, value: NumericTypeVar):
        """Validates value is within a configured numeric range"""
        if self._min is not None:
            if self._is_min_included:
                if value < self._min:  # type: ignore[operator]  # bound is a union
                    self.raise_error(value)
            else:
                if value <= self._min:  # type: ignore[operator]  # bound is a union
                    self.raise_error(value)

        if self._max is not None:
            if self._is_max_included:
                if value > self._max:  # type: ignore[operator]  # bound is a union
                    self.raise_error(value)
            else:
                if value >= self._max:  # type: ignore[operator]  # bound is a union
                    self.raise_error(value)

    def raise_error(self, value: NumericTypeVar):
        raise ValueError(
            self.ERR_CODE,
            self,
            value,
            self._min,
            self._is_min_included,
            self._max,
            self._is_max_included,
        )

    def describe(self, err: ValueError) -> str:
        left = "[" if self._is_min_included else "("
        right = "]" if self._is_max_included else ")"
        low = "-inf" if self._min is None else self._min
        high = "inf" if self._max is None else self._max
        return f"Value is not in range {left}{low}, {high}{right}"
