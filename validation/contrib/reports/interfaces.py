"""The interface of a report builder: a visitor of the errors."""

__all__ = ("ErrorVisitor",)

import typing as t

from validation.base import BaseValidator
from validation.errors import UNKNOWN, ResultType

if t.TYPE_CHECKING:
    from validation.base import AnyOfValidator, NotValidator
    from validation.structural import (
        CollectionItemsValidator,
        DictValueValidator,
        MapItemsValidator,
        TupleValueValidator,
    )


class ErrorVisitor(t.Generic[ResultType]):
    """Builds a report of an error: one method a kind of failure.

    A validator's `accept` calls the method of its kind; the visitor
    decodes the error, takes the children through the public attributes
    of the validators and recurses with `visit`. The set of methods is
    closed: validators accept only this interface.
    """

    def visit(
        self,
        err: ValueError,
        source: t.Any = None,
        value: t.Any = UNKNOWN,
    ) -> ResultType:
        """Builds a report of an error: the entry point and the recursion.

        An error of the shape `ValueError(code, owner, value, *details)`
        with a validator as `owner` goes to `owner.accept`; any other goes
        to `visit_foreign` with `source`, the nearest known thing that ran,
        and `value`.
        """
        args = err.args
        if len(args) >= 3 and isinstance(args[0], str):
            owner = args[1]
            if isinstance(owner, BaseValidator):
                return owner.accept(self, err)
        return self.visit_foreign(source, err, value)

    def visit_leaf(
        self, validator: BaseValidator, err: ValueError
    ) -> ResultType:
        """The own check of a validator failed."""
        raise NotImplementedError(f"{self.__class__}.visit_leaf")

    def visit_custom(
        self, validator: BaseValidator, err: ValueError
    ) -> ResultType:
        """A custom structural validator failed; by default a leaf."""
        return self.visit_leaf(validator, err)

    def visit_not(
        self, validator: "NotValidator", err: ValueError
    ) -> ResultType:
        """An inverted validator passed."""
        raise NotImplementedError(f"{self.__class__}.visit_not")

    def visit_any_of(
        self, validator: "AnyOfValidator", err: ValueError
    ) -> ResultType:
        """All the alternatives of a disjunction failed.

        The errors of the alternatives are `err.args[3:]`, in the order of
        `validator.members`.
        """
        raise NotImplementedError(f"{self.__class__}.visit_any_of")

    def visit_tuple(
        self, validator: "TupleValueValidator", err: ValueError
    ) -> ResultType:
        """An item of a tuple failed."""
        raise NotImplementedError(f"{self.__class__}.visit_tuple")

    def visit_collection(
        self, validator: "CollectionItemsValidator", err: ValueError
    ) -> ResultType:
        """An item of a list or a set failed."""
        raise NotImplementedError(f"{self.__class__}.visit_collection")

    def visit_map(
        self, validator: "MapItemsValidator", err: ValueError
    ) -> ResultType:
        """A key or a value of a map failed."""
        raise NotImplementedError(f"{self.__class__}.visit_map")

    def visit_dict(
        self, validator: "DictValueValidator", err: ValueError
    ) -> ResultType:
        """A value of a dict failed, or a key is missing."""
        raise NotImplementedError(f"{self.__class__}.visit_dict")

    def visit_foreign(
        self, source: t.Any, err: ValueError, value: t.Any
    ) -> ResultType:
        """An error of another shape: a plain function, a custom exception.

        `source` is what ran (a validator or a function, the nearest known
        one, `None` if none), `value` the checked value, `UNKNOWN` when it
        is not known.
        """
        raise NotImplementedError(f"{self.__class__}.visit_foreign")
