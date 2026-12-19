import copy
import pickle
import typing as t
from unittest import TestCase

import validation
import validation.presets as vp
from validation import (
    BaseValueValidator,
    DictValidator,
    ListValidator,
    MapValidator,
    NumericValidator,
    SetValidator,
    SizeRangeValidator,
    SizeValidator,
    StringRegexValidator,
    TupleValidator,
    ValuesSetValidator,
)
from validation.contrib.errors import ViolationBuilder
from validation.structural import (
    CollectionItemsValidator,
    DictValueValidator,
    MapItemsValidator,
    TupleValueValidator,
)

if t.TYPE_CHECKING:
    ...


class TupleValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = TupleValidator(
            vp.bool_type_validator, vp.int_type_validator, vp.str_type_validator
        )
        assert v.items_validators[0] == vp.bool_type_validator
        assert v.items_validators[1] == vp.int_type_validator
        assert v.items_validators[2] == vp.str_type_validator

        v((True, 1, "a"))

        with self.assertRaises(ValueError):
            v("not-tuple")

        with self.assertRaises(ValueError):
            v((True, 1))

        with self.assertRaises(ValueError) as err_cm:
            v((True, "wrong", 1))
        err = err_cm.exception
        self.assertIs(type(err), ValueError)
        code, owner, item, index, inner = err.args
        self.assertEqual(code, "TUPLE_ITEM")
        self.assertIsInstance(owner, TupleValueValidator)
        self.assertEqual(item, "wrong")
        self.assertEqual(index, 1)
        self.assertIs(type(inner), ValueError)
        self.assertEqual(
            inner.args, ("TYPE", vp.int_type_validator, "wrong", (int,))
        )
        self.assertIs(err.__cause__, inner)

        iv = ~v
        iv("not-tuple")
        iv((True, 1))
        iv((True, "wrong", 1))

        with self.assertRaises(ValueError):
            iv((True, 1, "test"))

    def test_extension(self):
        v = TupleValidator(
            vp.bool_type_validator,
            vp.int_type_validator & NumericValidator(min=1, max=10),
            vp.str_type_validator & StringRegexValidator(pattern=r"[a-z]+"),
        )

        v((True, 5, "valid"))

        with self.assertRaises(ValueError):
            v((True, 0, "INVALID"))

    def test_the_members_are_the_type_the_size_and_the_items(self):
        v = TupleValidator(vp.bool_type_validator, vp.int_type_validator)

        self.assertIsInstance(v, validation.AllOfValidator)
        self.assertIsInstance(v._members, tuple)
        self.assertEqual(len(v._members), 3)
        self.assertIs(v._members[0], vp.tuple_type_validator)
        self.assertIsInstance(v._members[1], SizeValidator)
        self.assertIsInstance(v._members[2], TupleValueValidator)
        self.assertIs(v.items_validators[0], vp.bool_type_validator)
        self.assertIs(v.items_validators[1], vp.int_type_validator)


class ListValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = ListValidator(item_validator=vp.int_type_validator)
        assert v.item_validator == vp.int_type_validator
        assert v.size_validator is None

        v([1, 2, 3])

        with self.assertRaises(ValueError) as err_cm:
            v([1, 2, "wrong"])
        err = err_cm.exception
        self.assertIs(type(err), ValueError)
        code, owner, item, index, inner = err.args
        self.assertEqual(code, "COLLECTION_ITEM")
        self.assertIsInstance(owner, CollectionItemsValidator)
        self.assertEqual(item, "wrong")
        self.assertEqual(index, 2)
        self.assertEqual(
            inner.args, ("TYPE", vp.int_type_validator, "wrong", (int,))
        )
        self.assertIs(err.__cause__, inner)

        iv = ~v
        iv("not-list")
        iv([1, 2, "wrong"])

        with self.assertRaises(ValueError):
            iv([1, 2, 3])

    def test_basic_flow_with_size(self):
        v = ListValidator(
            item_validator=vp.int_type_validator,
            size_validator=SizeValidator(size=3),
        )
        assert v.item_validator == vp.int_type_validator
        assert isinstance(v.size_validator, SizeValidator)

        v([1, 2, 3])

        with self.assertRaises(ValueError):
            v([1, 2])

        iv = ~v
        iv("not-list")
        iv([1, 2, "wrong"])

        with self.assertRaises(ValueError):
            iv([1, 2, 3])

    def test_extension(self):
        base = ListValidator(
            item_validator=vp.float_type_validator
            & NumericValidator(min=1.0, max=10.0)
        )
        v = base & SizeRangeValidator(min=3, max=5)

        v([1.1, 2.2, 3.3])

        with self.assertRaises(ValueError):
            v([1.1, 2.2])

        with self.assertRaises(ValueError):
            v([1.1, 2.2, 11.0])

    def test_extending_a_list_validator_leaves_it_unchanged(self):
        base = ListValidator(item_validator=vp.float_type_validator)
        members = base._members

        v = base & SizeRangeValidator(min=3, max=5)

        self.assertIs(v._members[0], base)
        self.assertEqual(len(v._members), 2)
        self.assertEqual(base._members, members)
        base([1.1])
        with self.assertRaises(ValueError):
            v([1.1])

    def test_the_members_are_the_type_the_size_and_the_items(self):
        item = vp.int_type_validator
        size = SizeValidator(size=3)

        plain = ListValidator(item_validator=item)
        sized = ListValidator(item_validator=item, size_validator=size)

        self.assertIsInstance(plain, validation.AllOfValidator)
        self.assertIsInstance(plain._members, tuple)
        self.assertEqual(len(plain._members), 2)
        self.assertIs(plain._members[0], vp.list_type_validator)
        self.assertIs(plain.item_validator, item)
        self.assertEqual(len(sized._members), 3)
        self.assertIs(sized.size_validator, size)
        self.assertIs(sized.item_validator, item)

    def test_named_is_a_list_validator_sharing_the_members(self):
        base = ListValidator(item_validator=vp.int_type_validator)

        named = base.named("ints")

        self.assertIsNot(named, base)
        self.assertIsInstance(named, ListValidator)
        self.assertIs(named.item_validator, base.item_validator)
        self.assertEqual(named._members, base._members)
        named([1])
        with self.assertRaises(ValueError):
            named(["x"])


class SetValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = SetValidator(item_validator=vp.int_type_validator)
        assert v.item_validator == vp.int_type_validator
        assert v.size_validator is None

        v({1, 2, 3})

        with self.assertRaises(ValueError):
            v("not-set")

        with self.assertRaises(ValueError):
            v({1, 2, "wrong"})

    def test_basic_flow_with_size(self):
        v = SetValidator(
            item_validator=vp.int_type_validator,
            size_validator=SizeValidator(size=3),
        )
        assert v.item_validator == vp.int_type_validator
        assert isinstance(v.size_validator, SizeValidator)

        v({1, 2, 3})

        with self.assertRaises(ValueError):
            v({1, 2})

    def test_the_members_are_the_type_the_size_and_the_items(self):
        item = vp.int_type_validator
        size = SizeValidator(size=3)

        plain = SetValidator(item_validator=item)
        sized = SetValidator(item_validator=item, size_validator=size)

        self.assertIsInstance(plain, validation.AllOfValidator)
        self.assertEqual(len(plain._members), 2)
        self.assertIs(plain._members[0], vp.set_type_validator)
        self.assertIs(plain.item_validator, item)
        self.assertEqual(len(sized._members), 3)
        self.assertIs(sized.size_validator, size)
        self.assertIs(sized.item_validator, item)


class MapValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = MapValidator(
            key_validator=vp.str_type_validator,
            value_validator=vp.int_type_validator,
        )
        assert v.key_validator == vp.str_type_validator
        assert v.value_validator == vp.int_type_validator
        assert v.size_validator is None

        v({"a": 1, "b": 2})

        with self.assertRaises(ValueError):
            v("not-map")

        with self.assertRaises(ValueError) as err_cm:
            v({"a": 1, "b": "wrong"})
        err = err_cm.exception
        self.assertIs(type(err), ValueError)
        code, owner, item, key, inner = err.args
        self.assertEqual(code, "MAP_VALUE")
        self.assertIsInstance(owner, MapItemsValidator)
        self.assertEqual(item, "wrong")
        self.assertEqual(key, "b")
        self.assertEqual(
            inner.args, ("TYPE", vp.int_type_validator, "wrong", (int,))
        )
        self.assertIs(err.__cause__, inner)

        with self.assertRaises(ValueError) as err_cm:
            v({"a": 1, 2: 3})
        err = err_cm.exception
        self.assertIs(type(err), ValueError)
        code, owner, item, key, inner = err.args
        self.assertEqual(code, "MAP_KEY")
        self.assertIsInstance(owner, MapItemsValidator)
        self.assertEqual(item, 2)
        self.assertEqual(key, 2)
        self.assertEqual(inner.args, ("TYPE", vp.str_type_validator, 2, (str,)))
        self.assertIs(err.__cause__, inner)

        iv = ~v

        iv("not-map")
        iv({"a": 1, "b": "wrong"})
        iv({"a": 1, 2: 3})

        with self.assertRaises(ValueError):
            iv({"a": 1, "b": 2, "c": 3})

    def test_basic_flow_with_size(self):
        v = MapValidator(
            key_validator=vp.str_type_validator,
            value_validator=vp.int_type_validator,
            size_validator=SizeValidator(size=2),
        )
        assert v.key_validator == vp.str_type_validator
        assert v.value_validator == vp.int_type_validator
        assert isinstance(v.size_validator, SizeValidator)

        v({"a": 1, "b": 2})

        with self.assertRaises(ValueError):
            v({"a": 1})

        iv = ~v
        iv({"a": 1})

        with self.assertRaises(ValueError):
            iv({"a": 1, "b": 2})

    def test_extension(self):
        v = MapValidator(
            key_validator=vp.str_type_validator
            & StringRegexValidator(pattern=r"[a-z]+"),
            value_validator=vp.float_type_validator
            & NumericValidator(min=5.0, max=10.0),
        ) & SizeRangeValidator(min=2, max=3)

        v({"a": 5.5, "b": 7.7})

        with self.assertRaises(ValueError):
            v({"a": 6.66})

        with self.assertRaises(ValueError):
            v({"a": 7.7, "b": 11.0})

    def test_the_members_are_the_type_the_size_and_the_items(self):
        key = vp.str_type_validator
        value = vp.int_type_validator
        size = SizeValidator(size=2)

        plain = MapValidator(key_validator=key, value_validator=value)
        sized = MapValidator(key, value, size_validator=size)

        self.assertIsInstance(plain, validation.AllOfValidator)
        self.assertEqual(len(plain._members), 2)
        self.assertIs(plain._members[0], vp.dict_type_validator)
        self.assertIs(plain.key_validator, key)
        self.assertIs(plain.value_validator, value)
        self.assertEqual(len(sized._members), 3)
        self.assertIs(sized.size_validator, size)
        self.assertIs(sized.key_validator, key)
        self.assertIs(sized.value_validator, value)


class DictValidatorTestCase(TestCase):
    def test_basic_flow(self):
        sex_validator = ValuesSetValidator("male", "female")
        v = DictValidator(
            name=vp.str_type_validator
            & StringRegexValidator(pattern=r"[A-Z][a-z]+"),
            surname=vp.str_type_validator
            & StringRegexValidator(pattern=r"[A-Z][a-z]+"),
            sex=sex_validator,
            age=vp.int_type_validator
            & NumericValidator(
                min=1,
                is_min_included=True,
                max=100,
                is_max_included=True,
            ),
        )
        assert v.items_validators
        assert "name" in v.items_validators
        assert "surname" in v.items_validators
        assert "sex" in v.items_validators
        assert "age" in v.items_validators

        v({"name": "John", "surname": "Doe", "sex": "male", "age": 25})

        with self.assertRaises(ValueError) as err_cm:
            v({"name": "Adam", "surname": "Smith", "sex": "x", "age": 34})
        err = err_cm.exception
        self.assertIs(type(err), ValueError)
        code, owner, item, key, inner = err.args
        self.assertEqual(code, "DICT_ITEM")
        self.assertIsInstance(owner, DictValueValidator)
        self.assertEqual(item, "x")
        self.assertEqual(key, "sex")
        self.assertEqual(
            inner.args, ("VALUES", sex_validator, "x", ("male", "female"))
        )
        self.assertIs(err.__cause__, inner)

    def test_extension(self):
        name_validator = StringRegexValidator(pattern=r"[A-Z][a-z]+")
        v = DictValidator(
            name=vp.str_type_validator & name_validator,
            surname=vp.str_type_validator & name_validator,
        )

        v({"name": "John", "surname": "Doe"})

        with self.assertRaises(ValueError):
            v({"name": "Adam", "surname": "smith"})

    def test_the_members_are_the_type_and_the_items(self):
        v = DictValidator(a=vp.int_type_validator)

        self.assertIsInstance(v, validation.AllOfValidator)
        self.assertIsInstance(v._members, tuple)
        self.assertEqual(len(v._members), 2)
        self.assertIs(v._members[0], vp.dict_type_validator)
        self.assertIsInstance(v._members[1], DictValueValidator)
        self.assertIs(v.items_validators["a"], vp.int_type_validator)

    def test_the_items_validators_are_read_only(self):
        v = DictValidator(a=vp.int_type_validator)
        items = t.cast(t.Any, v.items_validators)

        with self.assertRaises(TypeError):
            items["b"] = vp.str_type_validator
        with self.assertRaises(TypeError):
            del items["a"]

        self.assertEqual(list(v.items_validators), ["a"])
        v({"a": 1})
        with self.assertRaises(ValueError):
            v({"a": "x"})

    def test_the_items_validators_of_a_value_validator_are_read_only(self):
        v = DictValueValidator(a=vp.int_type_validator)
        items = t.cast(t.Any, v.items_validators)

        with self.assertRaises(TypeError):
            items["b"] = vp.str_type_validator

        self.assertEqual(list(v.items_validators), ["a"])

    def test_the_items_validators_are_a_copy_of_the_given_ones(self):
        given: dict[str, t.Any] = {"a": vp.int_type_validator}
        v = DictValueValidator(**given)

        given["b"] = vp.str_type_validator
        given["a"] = vp.str_type_validator

        self.assertEqual(list(v.items_validators), ["a"])
        self.assertIs(v.items_validators["a"], vp.int_type_validator)
        v({"a": 1})
        with self.assertRaises(ValueError):
            v({"a": "x"})


PLAIN_ERROR = ValueError("plain message")


class OwnError(ValueError):
    pass


OWN_ERROR = OwnError("own message")


def raising_plain(value: t.Any) -> None:
    raise PLAIN_ERROR


def raising_own(value: t.Any) -> None:
    raise OWN_ERROR


class ItemsShapeTestCase(TestCase):
    def test_the_set_item_error_has_the_enumeration_index(self):
        v = SetValidator(item_validator=vp.int_type_validator)

        with self.assertRaises(ValueError) as err_cm:
            v({"wrong"})

        code, owner, item, index, inner = err_cm.exception.args
        self.assertEqual(code, "COLLECTION_ITEM")
        self.assertIsInstance(owner, CollectionItemsValidator)
        self.assertEqual(item, "wrong")
        self.assertEqual(index, 0)
        self.assertEqual(inner.args[0], "TYPE")

    def test_the_nested_errors_chain_down_to_the_leaf(self):
        v = DictValidator(tags=ListValidator(vp.str_type_validator))

        with self.assertRaises(ValueError) as err_cm:
            v({"tags": ["a", 1]})

        outer = err_cm.exception
        self.assertEqual(outer.args[0], "DICT_ITEM")
        self.assertEqual(outer.args[3], "tags")
        middle = outer.args[4]
        self.assertIs(outer.__cause__, middle)
        self.assertEqual(middle.args[0], "COLLECTION_ITEM")
        self.assertEqual(middle.args[3], 1)
        leaf = middle.args[4]
        self.assertIs(middle.__cause__, leaf)
        self.assertEqual(leaf.args, ("TYPE", vp.str_type_validator, 1, (str,)))

    def test_a_missing_dict_key_is_its_own_error(self):
        v = DictValidator(a=vp.int_type_validator)

        with self.assertRaises(ValueError) as err_cm:
            v({})

        code, _, value, key = err_cm.exception.args
        self.assertEqual((code, value, key), ("DICT_MISSING_KEY", {}, "a"))

    def test_a_valid_structure_raises_nothing(self):
        DictValidator(a=ListValidator(vp.int_type_validator))({"a": [1]})
        TupleValidator(vp.int_type_validator)((1,))
        MapValidator(vp.str_type_validator, vp.int_type_validator)({"a": 1})


class FunctionErrorsInStructuresTestCase(TestCase):
    def test_a_function_error_of_a_dict_item_is_the_inner_error(self):
        v = DictValidator(a=raising_plain)

        with self.assertRaises(ValueError) as err_cm:
            v({"a": 1})

        err = err_cm.exception
        self.assertEqual(err.args[0], "DICT_ITEM")
        self.assertEqual(err.args[2:4], (1, "a"))
        self.assertIs(err.args[4], PLAIN_ERROR)
        self.assertIs(err.__cause__, PLAIN_ERROR)

    def test_a_function_error_of_a_list_item_is_the_inner_error(self):
        v = ListValidator(raising_plain)

        with self.assertRaises(ValueError) as err_cm:
            v([5])

        self.assertEqual(err_cm.exception.args[0], "COLLECTION_ITEM")
        self.assertIs(err_cm.exception.args[4], PLAIN_ERROR)

    def test_a_function_error_of_a_tuple_item_is_the_inner_error(self):
        v = TupleValidator(raising_plain)

        with self.assertRaises(ValueError) as err_cm:
            v((5,))

        self.assertEqual(err_cm.exception.args[0], "TUPLE_ITEM")
        self.assertIs(err_cm.exception.args[4], PLAIN_ERROR)

    def test_a_function_error_of_a_map_value_is_the_inner_error(self):
        v = MapValidator(vp.str_type_validator, raising_plain)

        with self.assertRaises(ValueError) as err_cm:
            v({"k": 5})

        self.assertEqual(err_cm.exception.args[0], "MAP_VALUE")
        self.assertIs(err_cm.exception.args[4], PLAIN_ERROR)

    def test_a_function_error_of_a_map_key_is_the_inner_error(self):
        v = MapValidator(raising_plain, vp.int_type_validator)

        with self.assertRaises(ValueError) as err_cm:
            v({"k": 5})

        self.assertEqual(err_cm.exception.args[0], "MAP_KEY")
        self.assertIs(err_cm.exception.args[4], PLAIN_ERROR)

    def test_an_own_error_class_of_a_function_is_kept_as_it_is(self):
        v = DictValidator(a=raising_own)

        with self.assertRaises(ValueError) as err_cm:
            v({"a": 1})

        inner = err_cm.exception.args[4]
        self.assertIs(inner, OWN_ERROR)
        self.assertIs(type(inner), OwnError)

    def test_a_validator_raising_a_plain_error_is_kept_as_it_is(self):
        class PlainRaisingValidator(BaseValueValidator):
            def validate(self, value: t.Any) -> None:
                raise PLAIN_ERROR

        v = ListValidator(PlainRaisingValidator())

        with self.assertRaises(ValueError) as err_cm:
            v([1])

        self.assertIs(err_cm.exception.args[4], PLAIN_ERROR)

    def test_a_structural_validator_keeps_its_own_rule_name(self):
        i = vp.int_type_validator
        for expected, v in (
            ("list", ListValidator(i)),
            ("tuple", TupleValidator(i)),
            ("set", SetValidator(i)),
            ("map", MapValidator(i, i)),
            ("dict", DictValidator(a=i)),
        ):
            with self.subTest(name=expected):
                self.assertEqual(v.name, expected)

    def test_a_foreign_error_in_a_list_size_function_is_rule_list(self):
        v = ListValidator(vp.int_type_validator, raising_plain)

        with self.assertRaises(ValueError) as err_cm:
            v([1])
        violation = v.explain(err_cm.exception, ViolationBuilder())

        self.assertEqual(violation.code, "FOREIGN")
        self.assertEqual(violation.rule, "list")


class OptionalKeyTestCase(TestCase):
    def test_it_is_exported_by_the_package_and_the_module(self):
        from validation.structural import OptionalKey

        self.assertIs(validation.OptionalKey, OptionalKey)
        self.assertIn("OptionalKey", validation.__all__)

    def test_a_missing_optional_key_passes(self):
        v = DictValidator(
            a=validation.OptionalKey(vp.int_type_validator),
            b=vp.str_type_validator,
        )

        v({"b": "x"})
        v({"a": 1, "b": "x"})

    def test_a_present_optional_key_is_checked(self):
        v = DictValidator(
            a=validation.OptionalKey(vp.int_type_validator),
            b=vp.str_type_validator,
        )

        with self.assertRaises(ValueError) as err_cm:
            v({"a": "wrong", "b": "x"})
        err = err_cm.exception

        self.assertIs(type(err), ValueError)
        self.assertEqual(err.args[0], "DICT_ITEM")
        self.assertEqual(err.args[3], "a")
        self.assertEqual(err.args[4].args[0], "TYPE")

    def test_a_present_none_of_an_optional_key_is_checked(self):
        v = DictValidator(a=validation.OptionalKey(vp.int_type_validator))

        with self.assertRaises(ValueError):
            v({"a": None})

    def test_a_plain_key_beside_an_optional_one_is_required(self):
        v = DictValidator(
            a=validation.OptionalKey(vp.int_type_validator),
            b=vp.int_type_validator,
        )

        with self.assertRaises(ValueError) as err_cm:
            v({"a": 1})

        self.assertEqual(err_cm.exception.args[0], "DICT_MISSING_KEY")
        self.assertEqual(err_cm.exception.args[3], "b")

    def test_a_missing_key_fails_whatever_its_validator_accepts(self):
        v = DictValidator(a=vp.opt_int_type_validator)

        v({"a": None})
        v({"a": 1})
        with self.assertRaises(ValueError) as err_cm:
            v({})
        err = err_cm.exception

        self.assertIs(type(err), ValueError)
        self.assertEqual(DictValueValidator.ERR_MISSING_KEY, "DICT_MISSING_KEY")
        self.assertEqual(err.args[0], "DICT_MISSING_KEY")
        self.assertIsInstance(err.args[1], DictValueValidator)
        self.assertEqual(err.args[2], {})
        self.assertEqual(err.args[3], "a")

    def test_a_missing_key_is_reported_with_its_path(self):
        inner = DictValidator(b=vp.opt_int_type_validator)
        v = DictValidator(a=inner)

        with self.assertRaises(ValueError) as err_cm:
            v({"a": {}})
        violation = v.explain(err_cm.exception, ViolationBuilder())

        self.assertEqual(violation.code, "DICT_MISSING_KEY")
        self.assertEqual(violation.path, ("a", "b"))

    def test_a_missing_key_is_reported_at_the_top_level(self):
        v = DictValidator(a=vp.opt_int_type_validator)

        with self.assertRaises(ValueError) as err_cm:
            v({})
        violation = v.explain(err_cm.exception, ViolationBuilder())

        self.assertEqual(violation.code, "DICT_MISSING_KEY")
        self.assertEqual(violation.path, ("a",))

    def test_a_missing_optional_key_is_skipped_for_any_validator(self):
        for inner in (
            vp.int_type_validator,
            vp.none_validator,
            vp.opt_int_type_validator,
            vp.int_type_validator | vp.str_type_validator,
        ):
            v = DictValidator(a=validation.OptionalKey(inner))
            with self.subTest(validator=inner):
                v({})
                v({"unrelated": 1})

    def test_items_validators_hold_the_wrapped_validator_itself(self):
        i = vp.int_type_validator
        s = vp.str_type_validator
        v = DictValidator(a=validation.OptionalKey(i), b=s)

        self.assertIs(v.items_validators["a"], i)
        self.assertIs(v.items_validators["b"], s)
        self.assertEqual(list(v.items_validators), ["a", "b"])

    def test_optional_keys_are_a_frozenset_of_names(self):
        v = DictValidator(
            a=validation.OptionalKey(vp.int_type_validator),
            b=vp.str_type_validator,
            c=validation.OptionalKey(vp.str_type_validator),
        )

        self.assertIsInstance(v.optional_keys, frozenset)
        self.assertEqual(v.optional_keys, frozenset({"a", "c"}))

    def test_optional_keys_are_empty_without_optional_key(self):
        v = DictValidator(a=vp.int_type_validator)

        self.assertEqual(v.optional_keys, frozenset())

    def test_the_value_validator_has_optional_keys_too(self):
        v = DictValueValidator(
            a=validation.OptionalKey(vp.int_type_validator),
            b=vp.str_type_validator,
        )

        self.assertEqual(v.optional_keys, frozenset({"a"}))
        self.assertIs(v.items_validators["a"], vp.int_type_validator)

    def test_an_error_of_an_optional_key_is_explained_by_its_path(self):
        v = DictValidator(a=validation.OptionalKey(vp.int_type_validator))

        with self.assertRaises(ValueError) as err_cm:
            v({"a": "wrong"})
        violation = v.explain(err_cm.exception, ViolationBuilder())

        self.assertEqual(violation.path, ("a",))
        self.assertEqual(violation.code, "TYPE")


class WithExtra(DictValueValidator):
    def __init__(self, **kwargs: t.Any):
        super().__init__(**kwargs)
        self.extra = 5


class DictValueValidatorCopyTestCase(TestCase):
    def copies(self, v: DictValueValidator) -> list[tuple[str, t.Any]]:
        return [
            ("pickle", pickle.loads(pickle.dumps(v))),
            ("copy", copy.copy(v)),
            ("deepcopy", copy.deepcopy(v)),
        ]

    def test_a_copy_keeps_the_custom_name(self):
        n = DictValueValidator(a=vp.int_type_validator).named("custom")

        for label, restored in self.copies(n):
            with self.subTest(how=label):
                self.assertEqual(restored.name, "custom")

    def test_a_copy_keeps_the_subclass_attribute(self):
        v = WithExtra(a=vp.int_type_validator)

        for label, restored in self.copies(v):
            with self.subTest(how=label):
                self.assertIsInstance(restored, WithExtra)
                self.assertEqual(restored.extra, 5)

    def test_a_copy_keeps_the_validators_and_optional_keys(self):
        v = DictValueValidator(
            a=validation.OptionalKey(vp.int_type_validator),
            b=vp.str_type_validator,
        )

        for label, restored in self.copies(v):
            with self.subTest(how=label):
                self.assertEqual(list(restored.items_validators), ["a", "b"])
                self.assertEqual(restored.optional_keys, frozenset({"a"}))
                restored({"b": "x"})
                with self.assertRaises(ValueError):
                    restored({"a": "wrong", "b": "x"})

    def test_the_items_of_a_copy_are_a_read_only_view(self):
        v = DictValueValidator(a=vp.int_type_validator)

        for label, restored in self.copies(v):
            with self.subTest(how=label):
                with self.assertRaises(TypeError):
                    restored.items_validators["a"] = vp.str_type_validator

    def test_a_copy_does_not_share_the_items_with_the_original(self):
        v = DictValueValidator(a=vp.int_type_validator)

        for label, restored in self.copies(v):
            with self.subTest(how=label):
                self.assertIsNot(restored.items_validators, v.items_validators)
