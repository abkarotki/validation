__all__ = (
    "ValidatorType",
    "ValidatorInterface",
    "ValueValidatorInterface",
)

import typing as t

if t.TYPE_CHECKING:
    ...


ValueTypeVar = t.TypeVar("ValueTypeVar")
ValidatorType = t.Union[
    "ValidatorInterface[ValueTypeVar]", t.Callable[[ValueTypeVar], None]
]


class ValidatorInterface(t.Generic[ValueTypeVar]):
    def __call__(self, value: ValueTypeVar):
        raise NotImplementedError(f"{self.__class__}.__call__")

    def clone(self) -> t.Self:
        raise NotImplementedError(f"{self.__class__}.clone")

    def conjoin(self, *args: "ValidatorType[ValueTypeVar]"):
        raise NotImplementedError(f"{self.__class__}.conjoin")

    def disjoin(self, *args: "ValidatorType[ValueTypeVar]"):
        raise NotImplementedError(f"{self.__class__}.disjoin")

    def invert(self):
        raise NotImplementedError(f"{self.__class__}.invert")

    def set_final(self):
        raise NotImplementedError(f"{self.__class__}.set_final")

    def __and__(
        self, other: "ValidatorType[ValueTypeVar]"
    ) -> "ValidatorInterface[ValueTypeVar]":
        raise NotImplementedError(f"{self.__class__}.__and__")

    def __iand__(self, other: "ValidatorType[ValueTypeVar]"):
        raise NotImplementedError(f"{self.__class__}.__iand__")

    def __or__(
        self, other: "ValidatorType[ValueTypeVar]"
    ) -> "ValidatorInterface[ValueTypeVar]":
        raise NotImplementedError(f"{self.__class__}.__or__")

    def __ior__(self, other: "ValidatorType[ValueTypeVar]"):
        raise NotImplementedError(f"{self.__class__}.__ior__")

    def __invert__(self) -> "ValidatorInterface[ValueTypeVar]":
        raise NotImplementedError(f"{self.__class__}.__invert__")


class ValueValidatorInterface(
    ValidatorInterface[ValueTypeVar], t.Generic[ValueTypeVar]
):
    def validate(self, value: ValueTypeVar) -> bool:
        raise NotImplementedError(f"{self.__class__}.validate")

    def get_error_message(self, value: ValueTypeVar) -> str:
        raise NotImplementedError(f"{self.__class__}.get_error_message")

    def get_inverted_error_message(self, value: ValueTypeVar) -> str:
        raise NotImplementedError(
            f"{self.__class__}.get_inverted_error_message"
        )
