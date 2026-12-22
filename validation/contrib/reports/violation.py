__all__ = (
    "Violation",
    "ViolationBuilder",
)

import typing as t
from dataclasses import dataclass

from validation.errors import UNKNOWN

from .interfaces import ErrorVisitor

if t.TYPE_CHECKING:
    from validation.base import AnyOfValidator, BaseValidator, NotValidator
    from validation.structural import (
        CollectionItemsValidator,
        DictValueValidator,
        MapItemsValidator,
        TupleValueValidator,
    )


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
    """Builds the tree of `Violation` of an error.

    Use it as `ViolationBuilder().visit(err)`.
    """

    @staticmethod
    def _nest(prefix: tuple[t.Hashable, ...], inner: Violation) -> Violation:
        inner.path = (*prefix, *inner.path)
        return inner

    def visit_leaf(
        self, validator: "BaseValidator", err: ValueError
    ) -> Violation:
        return Violation(
            code=err.args[0],
            rule=validator.name,
            message=validator.describe(err),
            value_type=_type_name(err.args[2]),
        )

    def visit_not(
        self, validator: "NotValidator", err: ValueError
    ) -> Violation:
        return Violation(
            code=err.args[0],
            rule=f"not_{validator.name}",
            message="Inverted validator",
            value_type=_type_name(err.args[2]),
        )

    def visit_any_of(
        self, validator: "AnyOfValidator", err: ValueError
    ) -> Violation:
        value = err.args[2]
        return Violation(
            code=err.args[0],
            rule=validator.own_name or "any_of",
            message="Value does not match any of the alternatives",
            value_type=_type_name(value),
            alternatives=tuple(
                self.visit(inner, member, value)
                for member, inner in zip(validator.members, err.args[3:])
            ),
        )

    def visit_tuple(
        self, validator: "TupleValueValidator", err: ValueError
    ) -> Violation:
        _, _, item, ind, inner = err.args
        source = validator.items_validators[ind]
        return self._nest((ind,), self.visit(inner, source, item))

    def visit_collection(
        self, validator: "CollectionItemsValidator", err: ValueError
    ) -> Violation:
        _, _, item, ind, inner = err.args
        return self._nest((ind,), self.visit(inner, validator.validator, item))

    def visit_map(
        self, validator: "MapItemsValidator", err: ValueError
    ) -> Violation:
        code, _, item, key, inner = err.args
        if code == validator.ERR_MAP_KEY:
            source = validator.key_validator
            return self._nest((key, "<key>"), self.visit(inner, source, item))
        source = validator.value_validator
        return self._nest((key,), self.visit(inner, source, item))

    def visit_dict(
        self, validator: "DictValueValidator", err: ValueError
    ) -> Violation:
        if err.args[0] == validator.ERR_MISSING_KEY:
            return self._nest((err.args[3],), self.visit_leaf(validator, err))
        _, _, item, key, inner = err.args
        source = validator.items_validators[key]
        return self._nest((key,), self.visit(inner, source, item))

    def visit_foreign(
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
