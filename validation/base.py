__all__ = (
    "BaseValidator",
    "BaseValueValidator",
)

import logging
import pickle
import typing as t

from .interfaces import ValidatorInterface

if t.TYPE_CHECKING:
    from .interfaces import ValidatorType


logger = logging.getLogger(__name__)


class BaseValidator(ValidatorInterface):

    _conjoined: list["ValidatorType"]
    _disjoined: list["ValidatorType"]
    _is_direct: bool = True
    _is_final: bool = False

    def __new__(cls, *args, **kwargs):
        instance = super().__new__(cls)
        instance._conjoined = []
        instance._disjoined = []
        return instance

    def __call__(self, value: t.Any):
        try:
            self._do_validate(value=value)
        except ValueError as err:
            if self._is_direct:
                raise err
        else:
            if not self._is_direct:
                raise ValueError("Inverted validator", self, value)

    def _do_validate(self, value: t.Any):
        try:
            self._do_conjunctions_validate(value=value)
        except ValueError as err:
            if not self._disjoined:
                raise
            self._do_disjunctions_validate(value=value, error=err)

    def _do_conjunctions_validate(self, value: t.Any):
        for validator in self._conjoined:
            try:
                validator(value)
            except ValueError as err:
                raise err

    def _do_disjunctions_validate(self, value: t.Any, error: ValueError):
        errors_acc: list[ValueError] = [error]
        for validator in self._disjoined:
            try:
                validator(value)
            except ValueError as err:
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

        cloned_conjoined = []
        for v in cloned._conjoined:
            if isinstance(v, BaseValidator):
                cloned_conjoined.append(v.clone())
            else:
                cloned_conjoined.append(v)
        cloned._conjoined = cloned_conjoined

        cloned_disjoined = []
        for v in cloned._disjoined:
            if isinstance(v, BaseValidator):
                cloned_disjoined.append(v.clone())
            else:
                cloned_disjoined.append(v)
        cloned._disjoined = cloned_disjoined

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


class BaseValueValidator(BaseValidator):
    def __new__(cls, *args, **kwargs) -> t.Self:
        v: t.Self = super().__new__(cls, *args, **kwargs)
        v.conjoin(v.validate)
        return v

    def validate(self, value: t.Any):
        raise NotImplementedError(f"{self.__class__}.validate")
