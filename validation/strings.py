__all__ = (
    "StringLenValidator",
    "StringRegexValidator",
)

import logging
import re
import typing as t

from .base import BaseValueValidator
from .common import SizeRangeValidator

if t.TYPE_CHECKING:
    ...


logger = logging.getLogger(__name__)


class StringLenValidator(SizeRangeValidator[str]): ...


class StringRegexValidator(BaseValueValidator[str]):
    def __init__(self, pattern: str):
        self._cre = re.compile(pattern)

    def validate(self, value: str) -> bool:
        return self._cre.match(value) is not None

    def get_error_message(self, value: str) -> str:
        return f"Value does not match the regex pattern {self._cre.pattern}"

    def get_inverted_error_message(self, value: str) -> str:
        return f"Value matches the regex pattern {self._cre.pattern}"
