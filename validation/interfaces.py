__all__ = (
    "ValidatorType",
    "ValidatorInterface",
)

import typing as t

if t.TYPE_CHECKING:
    ...


ValueTypeVar = t.TypeVar("ValueTypeVar", contravariant=True)

ValidatorType = t.Callable[[ValueTypeVar], None]


class ValidatorInterface(t.Generic[ValueTypeVar]):
    def __call__(self, value: ValueTypeVar) -> None:
        raise NotImplementedError(f"{self.__class__}.__call__")

    def __and__(
        self, other: "ValidatorType[ValueTypeVar]"
    ) -> "ValidatorInterface[ValueTypeVar]":
        raise NotImplementedError(f"{self.__class__}.__and__")

    def __or__(
        self, other: "ValidatorType[ValueTypeVar]"
    ) -> "ValidatorInterface[ValueTypeVar]":
        raise NotImplementedError(f"{self.__class__}.__or__")

    def __invert__(self) -> "ValidatorInterface[ValueTypeVar]":
        raise NotImplementedError(f"{self.__class__}.__invert__")
