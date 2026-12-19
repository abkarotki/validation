__all__ = ("StringRegexValidator",)

import re
import typing as t

from .base import BaseValueValidator

if t.TYPE_CHECKING:
    ...


class StringRegexValidator(BaseValueValidator[str]):
    ERR_CODE = "REGEX"

    def __init__(self, pattern: str):
        self._cre = re.compile(pattern)

    def validate(self, value: str):
        if self._cre.match(value) is None:
            raise ValueError(self.ERR_CODE, self, value, self._cre.pattern)

    def describe(self, err: ValueError) -> str:
        return f"Value does not match with regex pattern {self._cre.pattern!r}"
