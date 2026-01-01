__all__ = (
    "TupleValidator",
    "TupleValueValidator",
)

import logging
import typing as t

from .base import BaseValidator, BaseValueValidator
from .common import SizeValidator
from .presets import tuple_type_validator

if t.TYPE_CHECKING:
    from .interfaces import ValidatorType


logger = logging.getLogger(__name__)
ValueTypeVar = t.TypeVar("ValueTypeVar")
TupleTypeVar = t.TypeVar("TupleTypeVar", bound=tuple)
SequenceTypeVar = t.TypeVar("SequenceTypeVar", bound=t.Sequence)


class TupleValueValidator(
    BaseValueValidator[TupleTypeVar], t.Generic[TupleTypeVar]
):

    def __init__(self, *args: "ValidatorType"):
        self._validators = args

    @property
    def validators(self) -> tuple["ValidatorType", ...]:
        return self._validators

    def validate(self, value: TupleTypeVar) -> bool:
        for _v, _i in zip(self.validators, value):
            _v(_i)

        return True


class TupleValidator(BaseValidator[TupleTypeVar], t.Generic[TupleTypeVar]):
    def __init__(self, *args: "ValidatorType"):
        self._tuple_validator = TupleValueValidator[TupleTypeVar](*args)
        self.conjoin(
            tuple_type_validator,
            SizeValidator(size=len(args)),
            self._tuple_validator,
        )

    @property
    def validators(self) -> tuple["ValidatorType", ...]:
        return self._tuple_validator.validators
