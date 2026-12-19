__all__ = (
    "ValidatorType",
    "ValidatorInterface",
)

import typing as t

if t.TYPE_CHECKING:
    ...


ValidatorType = t.Callable[[t.Any], None]


class ValidatorInterface:
    def __call__(self, value: t.Any):
        raise NotImplementedError(f"{self.__class__}.__call__")

    def __and__(self, other: "ValidatorType") -> "ValidatorInterface":
        raise NotImplementedError(f"{self.__class__}.__and__")

    def __or__(self, other: "ValidatorType") -> "ValidatorInterface":
        raise NotImplementedError(f"{self.__class__}.__or__")

    def __invert__(self) -> "ValidatorInterface":
        raise NotImplementedError(f"{self.__class__}.__invert__")
