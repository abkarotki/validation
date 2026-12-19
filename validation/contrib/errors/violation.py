__all__ = (
    "Violation",
    "ViolationBuilder",
)

import typing as t
from dataclasses import dataclass

from validation.errors import UNKNOWN, ErrorVisitor

if t.TYPE_CHECKING:
    from ..base import BaseValidator


@dataclass(slots=True, kw_only=True, eq=False)
class Violation:
    """A description of a failed check.

    The checked value is never stored: only the name of its type.
    """

    code: str
    rule: str
    message: str
    path: tuple[t.Hashable, ...] = ()
    value_type: str = ""
    alternatives: tuple["Violation", ...] = ()


def _type_name(value: t.Any) -> str:
    return "" if value is UNKNOWN else type(value).__name__


class ViolationBuilder(ErrorVisitor[Violation]):
    """Builds the tree of `Violation` of an error."""

    def leaf(self, validator: "BaseValidator", err: ValueError) -> Violation:
        return Violation(
            code=err.args[0],
            rule=validator.name,
            message=validator.describe(err),
            value_type=_type_name(err.args[2]),
        )

    def inverted(
        self, validator: "BaseValidator", err: ValueError
    ) -> Violation:
        return Violation(
            code=err.args[0],
            rule=f"not_{validator.name}",
            message="Inverted validator",
            value_type=_type_name(err.args[2]),
        )

    def any_of(
        self,
        validator: "BaseValidator",
        err: ValueError,
        alternatives: list[Violation],
    ) -> Violation:
        return Violation(
            code=err.args[0],
            rule=validator.own_name or "any_of",
            message="Value does not match any of the alternatives",
            value_type=_type_name(err.args[2]),
            alternatives=tuple(alternatives),
        )

    def item(
        self, validator: "BaseValidator", key: t.Hashable, inner: Violation
    ) -> Violation:
        inner.path = (key, *inner.path)
        return inner

    def map_key(
        self, validator: "BaseValidator", key: t.Hashable, inner: Violation
    ) -> Violation:
        inner.path = (key, "<key>", *inner.path)
        return inner

    def foreign(
        self, source: t.Any, err: ValueError, value: t.Any
    ) -> Violation:
        name = getattr(source, "name", None)
        if not isinstance(name, str) or not name:
            name = getattr(source, "__name__", None)
        if not isinstance(name, str) or not name:
            name = "unknown"
        return Violation(
            code="FOREIGN",
            rule=name,
            message=str(err.args[0]) if err.args else "",
            value_type=_type_name(value),
        )
