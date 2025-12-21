__all__ = ("BaseValidator",)

import logging
import pickle
import typing as t

from .interfaces import ValidatorInterface

if t.TYPE_CHECKING:
    from interfaces import ValidatorType


logger = logging.getLogger(__name__)
ValueTypeVar = t.TypeVar("ValueTypeVar")
ValidationErrorType = ValueError | AssertionError


class BaseValidator(ValidatorInterface[ValueTypeVar], t.Generic[ValueTypeVar]):

    _conjoined: set["ValidatorType"]
    _disjoined: set["ValidatorType"]
    _is_direct: bool = True
    _is_final: bool = False

    def __new__(cls, *args, **kwargs):
        instance = super().__new__(cls)
        instance._conjoined = set()
        instance._disjoined = set()
        return instance

    def __call__(self, value: ValueTypeVar):
        try:
            self._do_self_validate(value=value)
        except (ValueError, AssertionError) as err:
            # invalid, no matter to check conjoined
            if not self._disjoined:
                raise err

            # try to find the first valid disjoined validator
            maybe_errors = self._do_disjunctions_validate(value=value)
            if not maybe_errors:
                # some of the disjoined validator is valid
                return

            maybe_errors.insert(0, err)
            raise ValueError(
                "All disjunction validators failed", value, *maybe_errors
            )
        else:
            # valid, no matter to check disjoined, just check all conjoined
            if not self._conjoined:
                return

            errors = self._do_conjunctions_validate(value=value)
            if errors:
                raise ValueError(
                    "Some of the conjunction validators failed", value, *errors
                )

    def _do_self_validate(self, value: ValueTypeVar):
        """Performs own direct or inverse validation"""
        criteria = self.validate(value=value)
        if self._is_direct:
            if not criteria:
                raise ValueError(self.get_error_message(value=value), value)
        else:
            if criteria:
                raise ValueError(
                    self.get_inverted_error_message(value=value), value
                )

    def _do_conjunctions_validate(
        self, value: ValueTypeVar
    ) -> list[ValidationErrorType]:
        errors_acc: list[ValidationErrorType] = []
        for validator in self._conjoined:
            try:
                validator(value)
            except (ValueError, AssertionError) as err:
                errors_acc.append(err)
        return errors_acc

    def _do_disjunctions_validate(
        self, value: ValueTypeVar
    ) -> t.Optional[list[ValidationErrorType]]:
        errors_acc: list[ValidationErrorType] = []
        for validator in self._disjoined:
            try:
                validator(value)
            except (ValueError, AssertionError) as err:
                errors_acc.append(err)
            else:
                return None
        return errors_acc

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
        for other in args:
            self._conjoined.add(other)

    def disjoin(self, *args: "ValidatorType"):
        self._check_is_final()
        for other in args:
            self._disjoined.add(other)

    def invert(self):
        self._check_is_final()
        self._is_direct = not self._is_direct

    def set_final(self):
        self._is_final = True

    def _check_is_final(self):
        if self._is_final:
            logger.error("%r is final. modification is forbidden.", self)
            raise RuntimeError("Validator is final and cannot be modified")
