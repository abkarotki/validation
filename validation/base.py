__all__ = (
    "BaseValidator",
    "BaseValueValidator",
)

import logging
import pickle
import re
import typing as t

from .errors import ValidationError, Violation
from .interfaces import ValidatorInterface

if t.TYPE_CHECKING:
    from .interfaces import ValidatorType


logger = logging.getLogger(__name__)


class BaseValidator(ValidatorInterface):

    rule_name: str = "base"

    _name: t.Optional[str] = None
    _conjoined: list["ValidatorType"]
    _disjoined: list["ValidatorType"]
    _is_direct: bool = True
    _is_final: bool = False

    @classmethod
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if "rule_name" not in cls.__dict__:
            name = re.sub(r"(?<!^)(?=[A-Z])", "_", cls.__name__).lower()
            cls.rule_name = name.removesuffix("_validator")

    def __new__(cls, *args, **kwargs):
        instance = super().__new__(cls)
        instance._conjoined = []
        instance._disjoined = []
        return instance

    @property
    def name(self) -> str:
        """The rule name of own violations."""
        return self._name or self.rule_name

    def __call__(self, value: t.Any):
        try:
            self._do_validate(value=value)
        except ValueError as err:
            if self._is_direct:
                raise err
        else:
            if not self._is_direct:
                raise ValidationError(
                    Violation(
                        rule=f"not_{self.name}",
                        message="Inverted validator",
                        value_type=type(value).__name__,
                    )
                )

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

    def named(self, name: str) -> t.Self:
        """Returns a clone with the given rule name.

        The name is the rule of the violations the validator raises itself:
        its own check, the inversion (`not_<name>`) and the failure of all
        alternatives of a disjunction. The violations of the members keep
        their names.
        """
        new = self.clone()
        new._name = name
        return new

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
            except ValidationError:
                raise
            except ValueError as err:
                raise _to_error(validator, err, value) from err

    def _do_disjunctions_validate(self, value: t.Any, error: ValueError):
        violations: list[Violation] = [t.cast(ValidationError, error).violation]
        for validator in self._disjoined:
            try:
                validator(value)
            except ValidationError as err:
                violations.append(err.violation)
            except ValueError as err:
                violations.append(_to_error(validator, err, value).violation)
            else:
                return None
        raise ValidationError(
            Violation(
                rule=self._name or "any_of",
                message="Value does not match any of the alternatives",
                value_type=type(value).__name__,
                alternatives=tuple(violations),
            )
        )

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

    def fail(self, value: t.Any, message: str) -> t.NoReturn:
        raise ValidationError(
            Violation(
                rule=self.name,
                message=message,
                value_type=type(value).__name__,
            )
        )


def _to_error(
    validator: "ValidatorType", err: ValueError, value: t.Any
) -> ValidationError:
    """Wraps a plain ValueError of a validator or a function."""
    owner = getattr(validator, "__self__", None)
    if isinstance(owner, BaseValidator):
        rule = owner.name
    else:
        rule = getattr(validator, "__name__", type(validator).__name__)
    return ValidationError(
        Violation(
            rule=rule,
            message=str(err.args[0]) if err.args else "",
            value_type=type(value).__name__,
        )
    )
