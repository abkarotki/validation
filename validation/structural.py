__all__ = (
    "TupleValueValidator",
    "TupleValidator",
    "CollectionItemsValidator",
    "ListValidator",
    "SetValidator",
    "MapItemsValidator",
    "MapValidator",
    "DictValueValidator",
    "DictValidator",
)

import typing as t

import validation.presets as vp

from .base import BaseValidator, BaseValueValidator, explain_error
from .common import SizeValidator
from .errors import ErrorVisitor, ResultType
from .interfaces import ValidatorType

if t.TYPE_CHECKING:
    ...


class TupleValueValidator(BaseValueValidator):
    ERR_CODE = "TUPLE_ITEM"

    def __init__(self, *args: "ValidatorType"):
        self._items_validators = args

    @property
    def items_validators(self) -> tuple["ValidatorType", ...]:
        return self._items_validators

    def validate(self, value: t.Any):
        for _ind, (_validator, _item) in enumerate(
            zip(self.items_validators, value)
        ):
            try:
                _validator(_item)
            except ValueError as err:
                raise ValueError(self.ERR_CODE, self, _item, _ind, err) from err

    def clone(self) -> t.Self:
        cloned: t.Self = super().clone()
        cloned_items_validators: list["ValidatorType"] = []
        for _v in cloned.items_validators:
            if isinstance(_v, BaseValidator):
                cloned_items_validators.append(_v.clone())
            else:
                cloned_items_validators.append(_v)
        cloned._items_validators = tuple(cloned_items_validators)
        return cloned

    def _accept_own(
        self, visitor: ErrorVisitor[ResultType], err: ValueError
    ) -> ResultType:
        _, _, item, ind, inner = err.args
        return visitor.item(
            self,
            ind,
            explain_error(inner, visitor, self.items_validators[ind], item),
        )


class TupleValidator(BaseValidator):
    def __init__(self, *args: "ValidatorType"):
        self.conjoin(
            vp.tuple_type_validator,
            SizeValidator(size=len(args)),
            TupleValueValidator(*args),
        )

    @property
    def items_validators(self) -> tuple["ValidatorType", ...]:
        return t.cast(
            "TupleValueValidator", self._conjoined[2]
        ).items_validators


class CollectionItemsValidator(BaseValueValidator):
    ERR_CODE = "COLLECTION_ITEM"

    def __init__(self, validator: "ValidatorType"):
        self._validator = validator

    @property
    def validator(self) -> "ValidatorType":
        return self._validator

    def validate(self, value: t.Any):
        for _ind, _item in enumerate(value):
            try:
                self.validator(_item)
            except ValueError as err:
                raise ValueError(self.ERR_CODE, self, _item, _ind, err) from err

    def clone(self) -> t.Self:
        cloned: t.Self = super().clone()
        if isinstance(cloned.validator, BaseValidator):
            cloned._validator = cloned.validator.clone()
        return cloned

    def _accept_own(
        self, visitor: ErrorVisitor[ResultType], err: ValueError
    ) -> ResultType:
        _, _, item, ind, inner = err.args
        return visitor.item(
            self, ind, explain_error(inner, visitor, self.validator, item)
        )


class ListValidator(BaseValidator):
    def __init__(
        self,
        item_validator: "ValidatorType",
        size_validator: t.Optional[ValidatorType] = None,
    ):
        self.conjoin(vp.list_type_validator)
        self._is_size_validator_set = False
        if size_validator is not None:
            self._is_size_validator_set = True
            self.conjoin(size_validator)
        self.conjoin(CollectionItemsValidator(validator=item_validator))

    @property
    def item_validator(self) -> "ValidatorType":
        if self._is_size_validator_set:
            return t.cast(
                "CollectionItemsValidator", self._conjoined[2]
            ).validator
        return t.cast("CollectionItemsValidator", self._conjoined[1]).validator

    @property
    def size_validator(self) -> t.Optional[ValidatorType]:
        if self._is_size_validator_set:
            return self._conjoined[1]
        return None


class SetValidator(BaseValidator):
    def __init__(
        self,
        item_validator: "ValidatorType",
        size_validator: t.Optional[ValidatorType] = None,
    ):
        self.conjoin(vp.set_type_validator)
        self._is_size_validator_set = False
        if size_validator is not None:
            self._is_size_validator_set = True
            self.conjoin(size_validator)
        self.conjoin(CollectionItemsValidator(validator=item_validator))

    @property
    def item_validator(self) -> "ValidatorType":
        if self._is_size_validator_set:
            return t.cast(
                "CollectionItemsValidator", self._conjoined[2]
            ).validator
        return t.cast("CollectionItemsValidator", self._conjoined[1]).validator

    @property
    def size_validator(self) -> t.Optional[ValidatorType]:
        if self._is_size_validator_set:
            return self._conjoined[1]
        return None


class MapItemsValidator(BaseValueValidator):
    ERR_CODE = "MAP_VALUE"
    ERR_MAP_KEY = "MAP_KEY"

    def __init__(
        self, key_validator: "ValidatorType", value_validator: "ValidatorType"
    ):
        self._key_validator = key_validator
        self._value_validator = value_validator

    @property
    def key_validator(self) -> "ValidatorType":
        return self._key_validator

    @property
    def value_validator(self) -> "ValidatorType":
        return self._value_validator

    def validate(self, value: t.Any):
        for _key, _value in value.items():
            try:
                self.key_validator(_key)
            except ValueError as err:
                raise ValueError(
                    self.ERR_MAP_KEY, self, _key, _key, err
                ) from err
            try:
                self.value_validator(_value)
            except ValueError as err:
                raise ValueError(
                    self.ERR_CODE, self, _value, _key, err
                ) from err

    def clone(self) -> t.Self:
        cloned: t.Self = super().clone()
        if isinstance(cloned.key_validator, BaseValidator):
            cloned._key_validator = cloned.key_validator.clone()
        if isinstance(cloned.value_validator, BaseValidator):
            cloned._value_validator = cloned.value_validator.clone()
        return cloned

    def _accept_own(
        self, visitor: ErrorVisitor[ResultType], err: ValueError
    ) -> ResultType:
        code, _, item, key, inner = err.args
        if code == self.ERR_MAP_KEY:
            return visitor.map_key(
                self,
                key,
                explain_error(inner, visitor, self.key_validator, item),
            )
        return visitor.item(
            self,
            key,
            explain_error(inner, visitor, self.value_validator, item),
        )


class MapValidator(BaseValidator):
    def __init__(
        self,
        key_validator: "ValidatorType",
        value_validator: "ValidatorType",
        size_validator: t.Optional[ValidatorType] = None,
    ):
        self.conjoin(vp.dict_type_validator)
        self._is_size_validator_set = False
        if size_validator is not None:
            self._is_size_validator_set = True
            self.conjoin(size_validator)
        self.conjoin(
            MapItemsValidator(
                key_validator=key_validator, value_validator=value_validator
            )
        )

    @property
    def key_validator(self) -> "ValidatorType":
        if self._is_size_validator_set:
            return t.cast("MapItemsValidator", self._conjoined[2]).key_validator
        return t.cast("MapItemsValidator", self._conjoined[1]).key_validator

    @property
    def value_validator(self) -> "ValidatorType":
        if self._is_size_validator_set:
            return t.cast(
                "MapItemsValidator", self._conjoined[2]
            ).value_validator
        return t.cast("MapItemsValidator", self._conjoined[1]).value_validator

    @property
    def size_validator(self) -> t.Optional[ValidatorType]:
        if self._is_size_validator_set:
            return self._conjoined[1]
        return None


class DictValueValidator(BaseValueValidator):
    ERR_CODE = "DICT_ITEM"

    def __init__(self, **kwargs: "ValidatorType"):
        # TODO2: use a read-only dict
        self._items_validators = kwargs

    @property
    def items_validators(self) -> dict[str, "ValidatorType"]:
        return self._items_validators

    def validate(self, value: t.Any):
        for _key, _validator in self.items_validators.items():
            _key_value = value.get(_key)
            try:
                _validator(_key_value)
            except ValueError as err:
                raise ValueError(
                    self.ERR_CODE, self, _key_value, _key, err
                ) from err

    def clone(self) -> t.Self:
        cloned: t.Self = super().clone()
        cloned_items_validators: dict[str, "ValidatorType"] = {}
        for _k, _v in cloned.items_validators.items():
            if isinstance(_v, BaseValidator):
                cloned_items_validators[_k] = _v.clone()
            else:
                cloned_items_validators[_k] = _v
        cloned._items_validators = cloned_items_validators
        return cloned

    def _accept_own(
        self, visitor: ErrorVisitor[ResultType], err: ValueError
    ) -> ResultType:
        _, _, item, key, inner = err.args
        return visitor.item(
            self,
            key,
            explain_error(inner, visitor, self.items_validators[key], item),
        )


class DictValidator(BaseValidator):
    def __init__(self, **kwargs: "ValidatorType"):
        self.conjoin(vp.dict_type_validator, DictValueValidator(**kwargs))

    @property
    def items_validators(self) -> dict[str, "ValidatorType"]:
        return t.cast("DictValueValidator", self._conjoined[1]).items_validators
