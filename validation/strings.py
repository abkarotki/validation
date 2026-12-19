__all__ = ("StringRegexValidator",)

import re
import typing as t

from .base import BaseValueValidator

if t.TYPE_CHECKING:
    ...


class StringRegexValidator(BaseValueValidator):
    rule_name = "regex"

    def __init__(self, pattern: str):
        self._cre = re.compile(pattern)

    def validate(self, value: str):
        if self._cre.match(value) is None:
            self.fail(
                value,
                "Value does not match with regex pattern "
                f"{self._cre.pattern!r}",
            )
