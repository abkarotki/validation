__all__ = (
    "BaseValidator",
    "BaseValueValidator",
    "AllOfValidator",
    "AnyOfValidator",
    "NotValidator",
    "explain_error",
)

import copy
import re
import typing as t

from .errors import UNKNOWN, ErrorVisitor, ResultType
from .interfaces import ValidatorInterface, ValidatorType, ValueTypeVar

OperandTypeVar = t.TypeVar("OperandTypeVar")


class BaseValidator(ValidatorInterface[ValueTypeVar]):

    ERR_CODE: str = "BASE"
    ERR_INVERTED: str = "INVERTED"
    ERR_ANY_OF: str = "ANY_OF"

    rule_name: str = "base"

    _name: t.Optional[str] = None

    @classmethod
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if "ERR_CODE" not in cls.__dict__:
            name = re.sub(r"(?<!^)(?=[A-Z])", "_", cls.__name__).upper()
            cls.ERR_CODE = name.removesuffix("_VALIDATOR")
        if "rule_name" not in cls.__dict__:
            cls.rule_name = cls.ERR_CODE.lower()

    @property
    def own_name(self) -> t.Optional[str]:
        """The name set by ``named``, ``None`` if there is none."""
        return self._name

    @property
    def name(self) -> str:
        """The rule name of own violations."""
        return self._name or self.rule_name

    @t.overload
    def __and__(
        self: "BaseValidator[OperandTypeVar]",
        other: "ValidatorType[OperandTypeVar]",
    ) -> "AllOfValidator[OperandTypeVar]": ...

    @t.overload
    def __and__(
        self: "BaseValidator[t.Sized]",
        other: "ValidatorType[OperandTypeVar]",
    ) -> "AllOfValidator[OperandTypeVar]": ...

    def __and__(self, other):
        return AllOfValidator(
            *_expand(self, AllOfValidator), *_expand(other, AllOfValidator)
        )

    @t.overload
    def __rand__(
        self: "BaseValidator[OperandTypeVar]",
        other: "ValidatorType[OperandTypeVar]",
    ) -> "AllOfValidator[OperandTypeVar]": ...

    @t.overload
    def __rand__(
        self: "BaseValidator[t.Sized]",
        other: "ValidatorType[OperandTypeVar]",
    ) -> "AllOfValidator[OperandTypeVar]": ...

    def __rand__(self, other):
        return AllOfValidator(
            *_expand(other, AllOfValidator), *_expand(self, AllOfValidator)
        )

    @t.overload
    def __or__(
        self: "BaseValidator[OperandTypeVar]",
        other: "ValidatorType[OperandTypeVar]",
    ) -> "AnyOfValidator[OperandTypeVar]": ...

    @t.overload
    def __or__(
        self: "BaseValidator[t.Sized]",
        other: "ValidatorType[OperandTypeVar]",
    ) -> "AnyOfValidator[OperandTypeVar]": ...

    def __or__(self, other):
        return AnyOfValidator(
            *_expand(self, AnyOfValidator), *_expand(other, AnyOfValidator)
        )

    @t.overload
    def __ror__(
        self: "BaseValidator[OperandTypeVar]",
        other: "ValidatorType[OperandTypeVar]",
    ) -> "AnyOfValidator[OperandTypeVar]": ...

    @t.overload
    def __ror__(
        self: "BaseValidator[t.Sized]",
        other: "ValidatorType[OperandTypeVar]",
    ) -> "AnyOfValidator[OperandTypeVar]": ...

    def __ror__(self, other):
        return AnyOfValidator(
            *_expand(other, AnyOfValidator), *_expand(self, AnyOfValidator)
        )

    def __invert__(self) -> "BaseValidator[ValueTypeVar]":
        return NotValidator(self)

    def named(self, name: str) -> t.Self:
        """Returns a copy with the given rule name.

        The copy shares everything but the name with the original. The name
        is the rule of the violations the validator raises itself: its own
        check, the inversion (`not_<name>`) and the failure of all
        alternatives of a disjunction. The violations of the members keep
        their names.
        """
        new = copy.copy(self)
        new._name = name
        return new

    def explain(
        self, err: ValueError, visitor: ErrorVisitor[ResultType]
    ) -> ResultType:
        """Builds a report of an error this validator raised."""
        return explain_error(err, visitor, self)

    def accept(
        self, visitor: ErrorVisitor[ResultType], err: ValueError
    ) -> ResultType:
        """Decodes an error whose owner is this validator."""
        return self._accept_own(visitor, err)

    def describe(self, err: ValueError) -> str:
        """The text of an error of the own check, built on demand."""
        return str(err.args[0])

    def _accept_own(
        self, visitor: ErrorVisitor[ResultType], err: ValueError
    ) -> ResultType:
        return visitor.leaf(self, err)


_ALIASES: set[t.Any] = set()


class BaseValueValidator(BaseValidator[ValueTypeVar]):
    @classmethod
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if cls.ERR_CODE in (cls.ERR_INVERTED, cls.ERR_ANY_OF):
            raise TypeError(
                f"{cls.__name__}: the code {cls.ERR_CODE!r} is reserved for "
                "the errors of inversion and disjunction; set another "
                "ERR_CODE"
            )
        # A leaf is called as its own check: no wrapper frame between the
        # caller and `validate`, which costs on every call and on every
        # error raised.
        # Only when the call is still the wrapper or an alias: a `__call__`
        # of a parent or a `validate` of a mixin must keep running.
        call = cls.__call__
        if call is BaseValueValidator.__call__ or call in _ALIASES:
            alias = cls.validate
            setattr(cls, "__call__", alias)
            _ALIASES.add(alias)

    def __call__(self, value: ValueTypeVar):
        self.validate(value)

    def validate(self, value: ValueTypeVar):
        raise NotImplementedError(f"{self.__class__}.validate")


class AllOfValidator(BaseValidator[ValueTypeVar]):
    """Passes a value that passes all of its members, checked in order.

    It has no violations of its own: the error of a member goes up as it
    is. The members are shared, never copied. For a long chain pass all
    the items to the constructor instead of combining them one by one.
    """

    def __init__(self, *members: "ValidatorType[ValueTypeVar]"):
        self._members: tuple["ValidatorType[ValueTypeVar]", ...] = members

    @property
    def name(self) -> str:
        """The own name, else the name of the first member.

        The node has no violations of its own: the name is what a report
        of a foreign error raised inside the chain calls it.
        """
        if self._name:
            return self._name
        if self._members and type(self) is AllOfValidator:
            return getattr(self._members[0], "name", None) or self.rule_name
        return self.rule_name

    def __call__(self, value: ValueTypeVar):
        for member in self._members:
            member(value)


class AnyOfValidator(BaseValidator[ValueTypeVar]):
    """Passes a value that passes any of its members, checked in order.

    When all fail it raises `ValueError(ERR_ANY_OF, self, value, *errors)`
    with the error of each member.
    """

    def __init__(self, *members: "ValidatorType[ValueTypeVar]"):
        self._members: tuple["ValidatorType[ValueTypeVar]", ...] = members

    def __call__(self, value: ValueTypeVar):
        errors: list[ValueError] = []
        for member in self._members:
            try:
                member(value)
            except ValueError as err:
                errors.append(err)
            else:
                return
        raise ValueError(self.ERR_ANY_OF, self, value, *errors)

    def accept(
        self, visitor: ErrorVisitor[ResultType], err: ValueError
    ) -> ResultType:
        value = err.args[2]
        return visitor.any_of(
            self,
            err,
            [
                explain_error(_err, visitor, _member, value)
                for _member, _err in zip(self._members, err.args[3:])
            ],
        )


class NotValidator(BaseValidator[ValueTypeVar]):
    """Passes a value its member rejects with a `ValueError`."""

    def __init__(self, member: "ValidatorType[ValueTypeVar]"):
        self._member: "ValidatorType[ValueTypeVar]" = member

    @property
    def name(self) -> str:
        """The own name, else the name of the member."""
        if self._name:
            return self._name
        return getattr(self._member, "name", None) or self.rule_name

    def __call__(self, value: ValueTypeVar):
        try:
            self._member(value)
        except ValueError:
            return
        raise ValueError(self.ERR_INVERTED, self, value)

    def __invert__(self) -> BaseValidator[ValueTypeVar]:
        member = self._member
        if (
            type(self) is NotValidator
            and self._name is None
            and isinstance(member, BaseValidator)
        ):
            return member
        return NotValidator(self)

    def accept(
        self, visitor: ErrorVisitor[ResultType], err: ValueError
    ) -> ResultType:
        return visitor.inverted(self, err)


def _expand(
    validator: "ValidatorType", kind: type[AllOfValidator | AnyOfValidator]
) -> tuple["ValidatorType", ...]:
    """The members of an unnamed node of exactly this kind, else itself."""
    if type(validator) is kind and validator._name is None:
        return t.cast(AllOfValidator, validator)._members
    return (validator,)


def explain_error(
    err: ValueError,
    visitor: ErrorVisitor[ResultType],
    source: t.Any,
    value: t.Any = UNKNOWN,
) -> ResultType:
    """Builds a report of an error by the validator that raised it.

    An error of another shape goes to `visitor.foreign` with `source`, the
    nearest known thing that ran, and `value`.
    """
    args = err.args
    if len(args) >= 3 and isinstance(args[0], str):
        owner = args[1]
        if isinstance(owner, BaseValidator):
            return owner.accept(visitor, err)
    return visitor.foreign(source, err, value)
