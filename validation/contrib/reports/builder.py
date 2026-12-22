__all__ = (
    "ReportBuilder",
    "type_name",
)

import typing as t

from validation.errors import UNKNOWN, ResultType

from .interfaces import ErrorVisitor

if t.TYPE_CHECKING:
    from validation.base import AnyOfValidator, BaseValidator, NotValidator
    from validation.structural import (
        CollectionItemsValidator,
        DictValueValidator,
        MapItemsValidator,
        TupleValueValidator,
    )


def type_name(value: t.Any) -> str:
    """The name of the type of a checked value, `""` when it is unknown."""
    return "" if value is UNKNOWN else type(value).__name__


class ReportBuilder(ErrorVisitor[ResultType]):
    """A report builder that walks the error and leaves the result to hooks.

    It decodes every kind of failure, recurses into the failed items and
    alternatives, and calls one hook for what it found. A subclass
    implements the hooks only: `leaf`, `inverted`, `any_of`, `item`,
    `map_key` and `foreign`. Use it as `Builder().visit(err)`.
    """

    def leaf(self, validator: "BaseValidator", err: ValueError) -> ResultType:
        """The own check of a validator failed."""
        raise NotImplementedError(f"{self.__class__}.leaf")

    def inverted(
        self, validator: "NotValidator", err: ValueError
    ) -> ResultType:
        """An inverted validator passed."""
        raise NotImplementedError(f"{self.__class__}.inverted")

    def any_of(
        self,
        validator: "AnyOfValidator",
        err: ValueError,
        alternatives: list[ResultType],
    ) -> ResultType:
        """All the alternatives failed; their reports are in their order."""
        raise NotImplementedError(f"{self.__class__}.any_of")

    def item(self, key: t.Hashable, inner: ResultType) -> ResultType:
        """An item (of a tuple, a collection, a dict or a map) failed."""
        raise NotImplementedError(f"{self.__class__}.item")

    def map_key(self, key: t.Hashable, inner: ResultType) -> ResultType:
        """The key of an item of a map failed."""
        raise NotImplementedError(f"{self.__class__}.map_key")

    def foreign(
        self, source: t.Any, err: ValueError, value: t.Any
    ) -> ResultType:
        """An error of another shape: a plain function, a custom exception."""
        raise NotImplementedError(f"{self.__class__}.foreign")

    def visit_leaf(
        self, validator: "BaseValidator", err: ValueError
    ) -> ResultType:
        return self.leaf(validator, err)

    def visit_not(
        self, validator: "NotValidator", err: ValueError
    ) -> ResultType:
        return self.inverted(validator, err)

    def visit_any_of(
        self, validator: "AnyOfValidator", err: ValueError
    ) -> ResultType:
        value = err.args[2]
        return self.any_of(
            validator,
            err,
            [
                self.visit(inner, member, value)
                for member, inner in zip(validator.members, err.args[3:])
            ],
        )

    def visit_tuple(
        self, validator: "TupleValueValidator", err: ValueError
    ) -> ResultType:
        _, _, item, ind, inner = err.args
        source = validator.items_validators[ind]
        return self.item(ind, self.visit(inner, source, item))

    def visit_collection(
        self, validator: "CollectionItemsValidator", err: ValueError
    ) -> ResultType:
        _, _, item, ind, inner = err.args
        return self.item(ind, self.visit(inner, validator.validator, item))

    def visit_map(
        self, validator: "MapItemsValidator", err: ValueError
    ) -> ResultType:
        code, _, item, key, inner = err.args
        if code == validator.ERR_MAP_KEY:
            source = validator.key_validator
            return self.map_key(key, self.visit(inner, source, item))
        source = validator.value_validator
        return self.item(key, self.visit(inner, source, item))

    def visit_dict(
        self, validator: "DictValueValidator", err: ValueError
    ) -> ResultType:
        if err.args[0] == validator.ERR_MISSING_KEY:
            return self.item(err.args[3], self.visit_leaf(validator, err))
        _, _, item, key, inner = err.args
        source = validator.items_validators[key]
        return self.item(key, self.visit(inner, source, item))

    def visit_foreign(
        self, source: t.Any, err: ValueError, value: t.Any
    ) -> ResultType:
        return self.foreign(source, err, value)
