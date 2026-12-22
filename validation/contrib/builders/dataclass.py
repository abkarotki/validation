__all__ = ("from_dataclass",)

import dataclasses
import datetime
import types
import typing as t
from decimal import Decimal

import validation.presets as vp
from validation.base import AllOfValidator, AnyOfValidator
from validation.common import ValuesSetValidator
from validation.interfaces import ValidatorType
from validation.structural import (
    CollectionItemsValidator,
    DictValidator,
    ListValidator,
    MapValidator,
    OptionalKey,
    SetValidator,
    TupleValidator,
)

_SCALARS: dict[t.Any, "ValidatorType[t.Any]"] = {
    bool: vp.bool_type_validator,
    int: vp.int_type_validator,
    float: vp.float_type_validator,
    str: vp.str_type_validator,
    Decimal: vp.decimal_type_validator,
    datetime.date: vp.date_type_validator,
    datetime.time: vp.time_type_validator,
    datetime.datetime: vp.datetime_type_validator,
    list: vp.list_type_validator,
    dict: vp.dict_type_validator,
    set: vp.set_type_validator,
    tuple: vp.tuple_type_validator,
    type(None): vp.none_validator,
    None: vp.none_validator,
}


def from_dataclass(cls: type) -> DictValidator:
    """Build a validator of a dict shaped like the dataclass `cls`.

    The validator checks the raw input and builds no object. Raises
    `TypeError` for a type it does not support and for a dataclass that
    refers to itself.
    """
    return _from_dataclass(cls, ())


def _from_dataclass(cls: t.Any, stack: tuple[type, ...]) -> DictValidator:
    if not (isinstance(cls, type) and dataclasses.is_dataclass(cls)):
        raise TypeError(f"{cls!r} is not a dataclass")
    try:
        hints = t.get_type_hints(cls, include_extras=True)
    except NameError as err:
        raise TypeError(
            f"Cannot resolve the annotations of {cls.__name__}: {err}"
        ) from err
    inner_stack = stack + (cls,)
    items: dict[str, t.Union["ValidatorType[t.Any]", OptionalKey]] = {}
    for _field in dataclasses.fields(cls):
        if not _field.init:
            continue
        try:
            _validator = _derive(hints[_field.name], inner_stack)
        except TypeError as err:
            raise TypeError(f"Field {_field.name!r}: {err}") from err
        if (
            _field.default is not dataclasses.MISSING
            or _field.default_factory is not dataclasses.MISSING
        ):
            items[_field.name] = OptionalKey(_validator)
        else:
            items[_field.name] = _validator
    return DictValidator(**items)


def _derive(tp: t.Any, stack: tuple[type, ...]) -> "ValidatorType[t.Any]":
    if tp is t.Any:
        return AllOfValidator()
    handler = _BY_ORIGIN.get(t.get_origin(tp))
    if handler is not None:
        return handler(t.get_args(tp), stack)
    return _derive_plain(tp, stack)


def _derive_plain(tp: t.Any, stack: tuple[type, ...]) -> "ValidatorType[t.Any]":
    try:
        return _SCALARS[tp]
    except (KeyError, TypeError):
        pass
    if isinstance(tp, type) and dataclasses.is_dataclass(tp):
        if tp in stack:
            raise TypeError(f"{tp.__name__} refers to itself")
        return _from_dataclass(tp, stack)
    raise TypeError(f"Unsupported type {tp!r}")


def _derive_annotated(
    args: tuple[t.Any, ...], stack: tuple[type, ...]
) -> "ValidatorType[t.Any]":
    base, *meta = args
    validators = [
        t.cast("ValidatorType[t.Any]", m) for m in meta if callable(m)
    ]
    return AllOfValidator(_derive(base, stack), *validators)


def _derive_union(
    args: tuple[t.Any, ...], stack: tuple[type, ...]
) -> "ValidatorType[t.Any]":
    return AnyOfValidator(*(_derive(a, stack) for a in args))


def _derive_literal(
    args: tuple[t.Any, ...], stack: tuple[type, ...]
) -> "ValidatorType[t.Any]":
    return ValuesSetValidator(*args)


def _derive_list(
    args: tuple[t.Any, ...], stack: tuple[type, ...]
) -> "ValidatorType[t.Any]":
    if not args:
        return vp.list_type_validator
    return ListValidator(_derive(args[0], stack))


def _derive_set(
    args: tuple[t.Any, ...], stack: tuple[type, ...]
) -> "ValidatorType[t.Any]":
    if not args:
        return vp.set_type_validator
    return SetValidator(_derive(args[0], stack))


def _derive_dict(
    args: tuple[t.Any, ...], stack: tuple[type, ...]
) -> "ValidatorType[t.Any]":
    if not args:
        return vp.dict_type_validator
    key, value = args
    return MapValidator(_derive(key, stack), _derive(value, stack))


def _derive_tuple(
    args: tuple[t.Any, ...], stack: tuple[type, ...]
) -> "ValidatorType[t.Any]":
    if not args:
        return vp.tuple_type_validator
    if len(args) == 2 and args[1] is Ellipsis:
        return AllOfValidator(
            vp.tuple_type_validator,
            CollectionItemsValidator(_derive(args[0], stack)),
        )
    return TupleValidator(*(_derive(a, stack) for a in args))


_Handler = t.Callable[
    [tuple[t.Any, ...], tuple[type, ...]], "ValidatorType[t.Any]"
]

_BY_ORIGIN: dict[t.Any, _Handler] = {
    t.Annotated: _derive_annotated,
    t.Union: _derive_union,
    types.UnionType: _derive_union,
    t.Literal: _derive_literal,
    list: _derive_list,
    set: _derive_set,
    dict: _derive_dict,
    tuple: _derive_tuple,
}
