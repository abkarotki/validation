"""The report of a failed check, built apart from the check.

A validator that fails raises a plain `ValueError` of one shape::

    ValueError(code, owner, value, *details)

`code` is the string constant of the class of `owner` (`ERR_CODE`, or a
more specific `ERR_*`), `owner` the validator that raised it, `value` the
checked value, `details` whatever the validator keeps for a report (the
expected size, the pattern). A structure puts the failed item, its key or
index and the inner error in the place of `details`. The checks never
build more than that: a report is built by `BaseValidator.explain` and an
`ErrorVisitor`, only when someone asks.
"""

__all__ = (
    "ErrorVisitor",
    "UNKNOWN",
)

import typing as t

if t.TYPE_CHECKING:
    from .base import BaseValidator

ResultType = t.TypeVar("ResultType")


class _Unknown:
    def __repr__(self) -> str:
        return "UNKNOWN"


UNKNOWN: t.Any = _Unknown()
"""The value of an error whose checked value is not known."""


class ErrorVisitor(t.Generic[ResultType]):
    """Builds a report of an error: one method a kind of failure.

    A validator decodes its own error and calls the method of its kind
    with the decoded parts; the visitor decides what it builds.
    """

    def leaf(self, validator: "BaseValidator", err: ValueError) -> ResultType:
        """The own check of a validator failed."""
        raise NotImplementedError(f"{self.__class__}.leaf")

    def inverted(
        self, validator: "BaseValidator", err: ValueError
    ) -> ResultType:
        """An inverted validator passed."""
        raise NotImplementedError(f"{self.__class__}.inverted")

    def any_of(
        self,
        validator: "BaseValidator",
        err: ValueError,
        alternatives: list[ResultType],
    ) -> ResultType:
        """All the alternatives of a disjunction failed, in their order."""
        raise NotImplementedError(f"{self.__class__}.any_of")

    def item(
        self,
        validator: "BaseValidator",
        key: t.Hashable,
        inner: ResultType,
    ) -> ResultType:
        """An item (a tuple, collection, dict item or a map value) failed."""
        raise NotImplementedError(f"{self.__class__}.item")

    def map_key(
        self,
        validator: "BaseValidator",
        key: t.Hashable,
        inner: ResultType,
    ) -> ResultType:
        """The key of a map item failed."""
        raise NotImplementedError(f"{self.__class__}.map_key")

    def foreign(
        self, source: t.Any, err: ValueError, value: t.Any
    ) -> ResultType:
        """An error of another shape: a plain function, a custom exception.

        `source` is what ran (a validator or a function, the nearest known
        one), `value` the checked value, `UNKNOWN` when it is not known.
        """
        raise NotImplementedError(f"{self.__class__}.foreign")
