"""The report of a failed check, built apart from the check.

A validator that fails raises a plain `ValueError` of one shape::

    ValueError(code, owner, value, *details)

`code` is the string constant of the class of `owner` (`ERR_CODE`, or a
more specific `ERR_*`), `owner` the validator that raised it, `value` the
checked value, `details` whatever the validator keeps for a report (the
expected size, the pattern). A structure puts the failed item, its key or
index and the inner error in the place of `details`. The checks never
build more than that: a report is built by an `ErrorVisitor`
(`validation.contrib.reports.interfaces`) that walks the error, only when
someone asks.
"""

__all__ = ("UNKNOWN",)

import typing as t

ResultType = t.TypeVar("ResultType")


class _Unknown:
    def __repr__(self) -> str:
        return "UNKNOWN"


UNKNOWN: t.Any = _Unknown()
"""The value of an error whose checked value is not known."""
