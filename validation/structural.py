__all__ = (
    "OptionalKey",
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

import types
import typing as t

import validation.presets as vp

from .base import AllOfValidator, BaseValueValidator
from .common import SizeValidator
from .errors import ResultType
from .interfaces import ValidatorType

if t.TYPE_CHECKING:
    from .contrib.reports.interfaces import ErrorVisitor

_MISSING = object()


class TupleValueValidator(BaseValueValidator[t.Any]):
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

    def accept(
        self, visitor: "ErrorVisitor[ResultType]", err: ValueError
    ) -> ResultType:
        return visitor.visit_tuple(self, err)


class TupleValidator(AllOfValidator[t.Any]):
    def __init__(self, *args: "ValidatorType"):
        super().__init__(
            vp.tuple_type_validator,
            SizeValidator(size=len(args)),
            TupleValueValidator(*args),
        )

    @property
    def items_validators(self) -> tuple["ValidatorType", ...]:
        return t.cast("TupleValueValidator", self.members[2]).items_validators


class CollectionItemsValidator(BaseValueValidator[t.Any]):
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

    def accept(
        self, visitor: "ErrorVisitor[ResultType]", err: ValueError
    ) -> ResultType:
        return visitor.visit_collection(self, err)


class ListValidator(AllOfValidator[t.Any]):
    def __init__(
        self,
        item_validator: "ValidatorType",
        size_validator: t.Optional[ValidatorType] = None,
    ):
        members: list["ValidatorType"] = [vp.list_type_validator]
        if size_validator is not None:
            members.append(size_validator)
        members.append(CollectionItemsValidator(validator=item_validator))
        super().__init__(*members)

    @property
    def item_validator(self) -> "ValidatorType":
        return t.cast("CollectionItemsValidator", self.members[-1]).validator

    @property
    def size_validator(self) -> t.Optional[ValidatorType]:
        if len(self.members) == 3:
            return self.members[1]
        return None


class SetValidator(AllOfValidator[t.Any]):
    def __init__(
        self,
        item_validator: "ValidatorType",
        size_validator: t.Optional[ValidatorType] = None,
    ):
        members: list["ValidatorType"] = [vp.set_type_validator]
        if size_validator is not None:
            members.append(size_validator)
        members.append(CollectionItemsValidator(validator=item_validator))
        super().__init__(*members)

    @property
    def item_validator(self) -> "ValidatorType":
        return t.cast("CollectionItemsValidator", self.members[-1]).validator

    @property
    def size_validator(self) -> t.Optional[ValidatorType]:
        if len(self.members) == 3:
            return self.members[1]
        return None


class MapItemsValidator(BaseValueValidator[t.Any]):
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

    def accept(
        self, visitor: "ErrorVisitor[ResultType]", err: ValueError
    ) -> ResultType:
        return visitor.visit_map(self, err)


class MapValidator(AllOfValidator[t.Any]):
    def __init__(
        self,
        key_validator: "ValidatorType",
        value_validator: "ValidatorType",
        size_validator: t.Optional[ValidatorType] = None,
    ):
        members: list["ValidatorType"] = [vp.dict_type_validator]
        if size_validator is not None:
            members.append(size_validator)
        members.append(
            MapItemsValidator(
                key_validator=key_validator, value_validator=value_validator
            )
        )
        super().__init__(*members)

    @property
    def key_validator(self) -> "ValidatorType":
        return t.cast("MapItemsValidator", self.members[-1]).key_validator

    @property
    def value_validator(self) -> "ValidatorType":
        return t.cast("MapItemsValidator", self.members[-1]).value_validator

    @property
    def size_validator(self) -> t.Optional[ValidatorType]:
        if len(self.members) == 3:
            return self.members[1]
        return None


class OptionalKey:
    """Marks a key of a `DictValidator` that the dict may lack.

    A missing optional key is skipped; a present one is checked, `None`
    included.
    """

    def __init__(self, validator: "ValidatorType"):
        self._validator = validator

    @property
    def validator(self) -> "ValidatorType":
        return self._validator


class DictValueValidator(BaseValueValidator[t.Any]):
    ERR_CODE = "DICT_ITEM"
    ERR_MISSING_KEY = "DICT_MISSING_KEY"

    def __init__(self, **kwargs: t.Union["ValidatorType", OptionalKey]):
        _items: dict[str, "ValidatorType"] = {}
        _optional: set[str] = set()
        for _key, _validator in kwargs.items():
            if isinstance(_validator, OptionalKey):
                _optional.add(_key)
                _items[_key] = _validator.validator
            else:
                _items[_key] = _validator
        self._items_validators = _items
        self._optional_keys = frozenset(_optional)

    @property
    def items_validators(self) -> t.Mapping[str, "ValidatorType"]:
        return types.MappingProxyType(self._items_validators)

    @property
    def optional_keys(self) -> frozenset[str]:
        return self._optional_keys

    def validate(self, value: t.Any):
        _optional = self._optional_keys
        for _key, _validator in self._items_validators.items():
            _key_value = value.get(_key, _MISSING)
            if _key_value is _MISSING:
                if _key in _optional:
                    continue
                raise ValueError(self.ERR_MISSING_KEY, self, value, _key)
            try:
                _validator(_key_value)
            except ValueError as err:
                raise ValueError(
                    self.ERR_CODE, self, _key_value, _key, err
                ) from err

    def describe(self, err: ValueError) -> str:
        return "Key is missing"

    def accept(
        self, visitor: "ErrorVisitor[ResultType]", err: ValueError
    ) -> ResultType:
        return visitor.visit_dict(self, err)


class DictValidator(AllOfValidator[t.Any]):
    def __init__(self, **kwargs: t.Union["ValidatorType", OptionalKey]):
        super().__init__(vp.dict_type_validator, DictValueValidator(**kwargs))

    @property
    def items_validators(self) -> t.Mapping[str, "ValidatorType"]:
        return t.cast("DictValueValidator", self.members[1]).items_validators

    @property
    def optional_keys(self) -> frozenset[str]:
        return t.cast("DictValueValidator", self.members[1]).optional_keys
