__all__ = (
    "BaseValidator",
    "BaseValueValidator",
)

import logging
import pickle
import typing as t

from .interfaces import ValidatorInterface, ValueValidatorInterface

if t.TYPE_CHECKING:
    from interfaces import ValidatorType


logger = logging.getLogger(__name__)
ValueTypeVar = t.TypeVar("ValueTypeVar")
ValidationErrorType = ValueError | AssertionError


class BaseValidator(ValidatorInterface[ValueTypeVar], t.Generic[ValueTypeVar]):

    _conjoined: list["ValidatorType"]
    _disjoined: list["ValidatorType"]
    _is_direct: bool = True
    _is_final: bool = False

    def __new__(cls, *args, **kwargs) -> t.Self:
        instance = super().__new__(cls)
        instance._conjoined = list()
        instance._disjoined = list()
        return instance

    def __call__(self, value: ValueTypeVar):
        try:
            self._do_validate_conjunctions(value=value)
        except (ValueError, AssertionError) as err:
            self._do_validate_disjunctions(error=err, value=value)

    def _do_validate_conjunctions(self, value: ValueTypeVar):
        for validator in self._conjoined:
            validator(value)

    def _do_validate_disjunctions(
        self, error: "ValidationErrorType", value: ValueTypeVar
    ):
        errors_acc: list["ValidationErrorType"] = [error]
        for validator in self._disjoined:
            try:
                validator(value)
            except (ValueError, AssertionError) as err:
                errors_acc.append(err)
            else:
                return None
        raise ValueError(*errors_acc)

    def __and__(self, other: "ValidatorType") -> t.Self:
        new = self.clone()
        new.conjoin(other)
        return new

    def __iand__(self, other: "ValidatorType") -> t.Self:
        self.conjoin(other)
        return self

    def __or__(self, other: "ValidatorType") -> t.Self:
        new = self.clone()
        new.disjoin(other)
        return new

    def __ior__(self, other: "ValidatorType") -> t.Self:
        self.disjoin(other)
        return self

    def __invert__(self) -> t.Self:
        new = self.clone()
        new.invert()
        return new

    def clone(self) -> t.Self:
        cloned = pickle.loads(pickle.dumps(self))
        cloned._is_final = False
        return cloned

    def conjoin(self, *args: "ValidatorType"):
        self._check_is_final()
        self._conjoined.extend(args)

    def disjoin(self, *args: "ValidatorType"):
        self._check_is_final()
        self._disjoined.extend(args)

    def invert(self):
        self._check_is_final()
        self._is_direct = not self._is_direct

    def set_final(self):
        self._is_final = True

    def _check_is_final(self):
        if self._is_final:
            logger.error("%r is final. modification is forbidden.", self)
            raise RuntimeError("Validator is final and cannot be modified")


class BaseValueValidator(
    ValueValidatorInterface[ValueTypeVar],
    BaseValidator[ValueTypeVar],
    t.Generic[ValueTypeVar],
):

    def __new__(cls, *args, **kwargs) -> t.Self:
        instance = super().__new__(cls, *args, **kwargs)
        instance.conjoin(instance._do_validate_self)
        return instance

    def _do_validate_self(self, value: ValueTypeVar) -> None:
        """Performs own direct or inverted validation"""
        criteria = self.validate(value=value)
        if self._is_direct:
            if not criteria:
                raise ValueError(self.get_error_message(value=value), value)
        else:
            if criteria:
                raise ValueError(
                    self.get_inverted_error_message(value=value), value
                )
