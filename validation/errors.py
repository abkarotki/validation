__all__ = (
    "Violation",
    "ValidationError",
)

import typing as t
from dataclasses import dataclass


@dataclass(slots=True, kw_only=True, eq=False)
class Violation:
    """A description of a failed check.

    The checked value is never stored: only the name of its type.
    """

    rule: str
    message: str
    path: tuple[str | int, ...] = ()
    value_type: str = ""
    alternatives: tuple["Violation", ...] = ()


class ValidationError(ValueError):
    """Raised by validators; holds the single `Violation` found."""

    def __init__(self, violation: Violation):
        super().__init__(violation)

    @property
    def violation(self) -> Violation:
        return t.cast(Violation, self.args[0])

    def __str__(self) -> str:
        violation = self.violation
        text = f"{violation.message} [{violation.rule}]"
        if violation.path:
            return f"{'.'.join(map(str, violation.path))}: {text}"
        return text

    def prefix(self, key: str | int) -> None:
        """Prepends a path element, in place."""
        violation = self.violation
        violation.path = (key, *violation.path)
