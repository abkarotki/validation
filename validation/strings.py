__all__ = ("StringRegexValidator",)

import re
import typing as t

from .base import BaseValueValidator

if t.TYPE_CHECKING:
    ...


class StringRegexValidator(BaseValueValidator):
    def __init__(self, pattern: str):
        self._cre = re.compile(pattern)

    def validate(self, value: str):
        if self._cre.match(value) is None:
            raise ValueError(
                "Value does not match with regex pattern",
                self,
                value,
                self._cre.pattern,
            )
