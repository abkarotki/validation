import typing as t
from unittest import TestCase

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
            vp.bool_type_validator, vp.int_type_validator, vp.str_type_validator
        )
        v = v.clone()
        v.items_validators[1].conjoin(NumericValidator(min=1, max=10))
        v.items_validators[2].conjoin(StringRegexValidator(pattern=r"[a-z]+"))

        v((True, 5, "valid"))

        with self.assertRaises(ValueError):
            v((True, 0, "INVALID"))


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
        v = ListValidator(item_validator=vp.float_type_validator)
        v = v.clone()
        v.conjoin(SizeRangeValidator(min=3, max=5))
        v.item_validator.conjoin(NumericValidator(min=1.0, max=10.0))
        v([1.1, 2.2, 3.3])

        with self.assertRaises(ValueError):
            v([1.1, 2.2])

        with self.assertRaises(ValueError):
            v([1.1, 2.2, 11.0])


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
            key_validator=vp.str_type_validator,
            value_validator=vp.float_type_validator,
        )
        v = v.clone()
        v &= SizeRangeValidator(min=2, max=3)
        v.key_validator.conjoin(StringRegexValidator(pattern=r"[a-z]+"))
        v.value_validator.conjoin(NumericValidator(min=5.0, max=10.0))
        v({"a": 5.5, "b": 7.7})

        with self.assertRaises(ValueError):
            v({"a": 6.66})

        with self.assertRaises(ValueError):
            v({"a": 7.7, "b": 11.0})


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
            v({"name": "Adam", "surname": "Smith", "age": 34})
        err = err_cm.exception
        self.assertIs(type(err), ValueError)
        code, owner, item, key, inner = err.args
        self.assertEqual(code, "DICT_ITEM")
        self.assertIsInstance(owner, DictValueValidator)
        self.assertIsNone(item)
        self.assertEqual(key, "sex")
        self.assertEqual(
            inner.args, ("VALUES", sex_validator, None, ("male", "female"))
        )
        self.assertIs(err.__cause__, inner)

    def test_extension(self):
        name_validator = StringRegexValidator(pattern=r"[A-Z][a-z]+")
        v = DictValidator(
            name=vp.str_type_validator,
            surname=vp.str_type_validator,
        )
        v = v.clone()
        v.items_validators["name"].conjoin(name_validator)
        v.items_validators["surname"].conjoin(name_validator)

        v({"name": "John", "surname": "Doe"})

        with self.assertRaises(ValueError):
            v({"name": "Adam", "surname": "smith"})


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

    def test_a_missing_dict_key_is_the_item_none(self):
        v = DictValidator(a=vp.int_type_validator)

        with self.assertRaises(ValueError) as err_cm:
            v({})

        code, _, item, key, _ = err_cm.exception.args
        self.assertEqual((code, item, key), ("DICT_ITEM", None, "a"))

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
