__all__ = (
    "BaseValidator",
    "BaseValueValidator",
    "explain_error",
)

import logging
import pickle
import re
import typing as t

from .errors import UNKNOWN, ErrorVisitor, ResultType
from .interfaces import ValidatorInterface

if t.TYPE_CHECKING:
    from .interfaces import ValidatorType


logger = logging.getLogger(__name__)


class BaseValidator(ValidatorInterface):

    ERR_CODE: str = "BASE"
    ERR_INVERTED: str = "INVERTED"
    ERR_ANY_OF: str = "ANY_OF"

    rule_name: str = "base"

    _name: t.Optional[str] = None
    _conjoined: list["ValidatorType"]
    _disjoined: list["ValidatorType"]
    _is_direct: bool = True
    _is_plain: bool = True
    _is_final: bool = False

    @classmethod
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if "ERR_CODE" not in cls.__dict__:
            name = re.sub(r"(?<!^)(?=[A-Z])", "_", cls.__name__).upper()
            cls.ERR_CODE = name.removesuffix("_VALIDATOR")
        if "rule_name" not in cls.__dict__:
            cls.rule_name = cls.ERR_CODE.lower()
        if cls.ERR_CODE in (cls.ERR_INVERTED, cls.ERR_ANY_OF):
            raise TypeError(
                f"{cls.__name__}: the code {cls.ERR_CODE!r} is reserved for "
                "the errors of inversion and disjunction; set another "
                "ERR_CODE"
            )

    def __new__(cls, *args, **kwargs):
        instance = super().__new__(cls)
        instance._conjoined = []
        instance._disjoined = []
        return instance

    @property
    def own_name(self) -> t.Optional[str]:
        """The name set by ``named``, ``None`` if there is none."""
        return self._name

    @property
    def name(self) -> str:
        """The rule name of own violations."""
        return self._name or self.rule_name

    def __call__(self, value: t.Any):
        if self._is_plain:
            for validator in self._conjoined:
                validator(value)
            return

        try:
            self._do_validate(value=value)
        except ValueError as err:
            if self._is_direct:
                raise err
        else:
            if not self._is_direct:
                raise ValueError(self.ERR_INVERTED, self, value)

    def __setstate__(self, state):
        self.__dict__.update(state)
        self._update_is_plain()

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

    def explain(
        self, err: ValueError, visitor: ErrorVisitor[ResultType]
    ) -> ResultType:
        """Builds a report of an error this validator raised."""
        return explain_error(err, visitor, self)

    def accept(
        self, visitor: ErrorVisitor[ResultType], err: ValueError
    ) -> ResultType:
        """Decodes an error whose owner is this validator."""
        code = err.args[0]
        if code == self.ERR_INVERTED:
            return visitor.inverted(self, err)
        if code == self.ERR_ANY_OF:
            value = err.args[2]
            sources = [self, *self._disjoined]
            return visitor.any_of(
                self,
                err,
                [
                    explain_error(_err, visitor, _src, value)
                    for _src, _err in zip(sources, err.args[3:])
                ],
            )
        return self._accept_own(visitor, err)

    def describe(self, err: ValueError) -> str:
        """The text of an error of the own check, built on demand."""
        return str(err.args[0])

    def conjoin(self, *args: "ValidatorType"):
        self._check_is_final()
        self._conjoined.extend(args)

    def disjoin(self, *args: "ValidatorType"):
        self._check_is_final()
        self._disjoined.extend(args)
        self._update_is_plain()

    def invert(self):
        self._check_is_final()
        self._is_direct = not self._is_direct
        self._update_is_plain()

    def set_final(self):
        self._is_final = True

    def _update_is_plain(self):
        self._is_plain = self._is_direct and not self._disjoined

    def _accept_own(
        self, visitor: ErrorVisitor[ResultType], err: ValueError
    ) -> ResultType:
        return visitor.leaf(self, err)

    def _do_validate(self, value: t.Any):
        try:
            self._do_conjunctions_validate(value=value)
        except ValueError as err:
            if not self._disjoined:
                raise
            self._do_disjunctions_validate(value=value, error=err)

    def _do_conjunctions_validate(self, value: t.Any):
        for validator in self._conjoined:
            validator(value)

    def _do_disjunctions_validate(self, value: t.Any, error: ValueError):
        errors_acc: list[ValueError] = [error]
        for validator in self._disjoined:
            try:
                validator(value)
            except ValueError as err:
                errors_acc.append(err)
            else:
                return None
        raise ValueError(self.ERR_ANY_OF, self, value, *errors_acc)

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
