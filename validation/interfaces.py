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

    def clone(self) -> "ValidatorInterface":
        raise NotImplementedError(f"{self.__class__}.clone")

    def conjoin(self, *args: "ValidatorType"):
        raise NotImplementedError(f"{self.__class__}.conjoin")

    def disjoin(self, *args: "ValidatorType"):
        raise NotImplementedError(f"{self.__class__}.disjoin")

    def invert(self):
        raise NotImplementedError(f"{self.__class__}.invert")

    def set_final(self):
        raise NotImplementedError(f"{self.__class__}.set_final")

    def __and__(self, other: "ValidatorType") -> "ValidatorInterface":
        raise NotImplementedError(f"{self.__class__}.__and__")

    def __iand__(self, other: "ValidatorType"):
        raise NotImplementedError(f"{self.__class__}.__iand__")

    def __or__(self, other: "ValidatorType") -> "ValidatorInterface":
        raise NotImplementedError(f"{self.__class__}.__or__")

    def __ior__(self, other: "ValidatorType"):
        raise NotImplementedError(f"{self.__class__}.__ior__")

    def __invert__(self) -> "ValidatorInterface":
        raise NotImplementedError(f"{self.__class__}.__invert__")
