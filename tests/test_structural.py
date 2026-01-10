import typing as t
from unittest import TestCase

import validation.presets as vp
from validation import (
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
        assert err.args[0] == "Invalid tuple item"
        assert err.args[1] == v._conjoined[2]
        assert err.args[2] == "wrong"
        assert err.args[3] == 1
        original_err = err.args[4]

        assert original_err.args[0] == "Value type is not one of enabled"
        assert original_err.args[1] == vp.int_type_validator
        assert original_err.args[2] == "wrong"
        assert original_err.args[3] == (int,)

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
        assert err.args[0] == "Invalid collection item"
        assert err.args[1] == v._conjoined[1]
        assert err.args[2] == "wrong"
        assert err.args[3] == 2

        original_err = err.args[4]
        assert original_err.args[0] == "Value type is not one of enabled"
        assert original_err.args[1] == vp.int_type_validator
        assert original_err.args[2] == "wrong"
        assert original_err.args[3] == (int,)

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
        assert err.args[0] == "Invalid map item"
        assert err.args[1] == v._conjoined[1]
        assert err.args[2] == "wrong"
        assert err.args[3] == "b"

        original_err = err.args[4]
        assert original_err.args[0] == "Value type is not one of enabled"
        assert original_err.args[1] == vp.int_type_validator
        assert original_err.args[2] == "wrong"
        assert original_err.args[3] == (int,)

        with self.assertRaises(ValueError) as err_cm:
            v({"a": 1, 2: 3})
        err = err_cm.exception
        assert err.args[0] == "Invalid map item"
        assert err.args[1] == v._conjoined[1]
        assert err.args[2] == 3
        assert err.args[3] == 2

        original_err = err.args[4]
        assert original_err.args[0] == "Value type is not one of enabled"
        assert original_err.args[1] == vp.str_type_validator
        assert original_err.args[2] == 2
        assert original_err.args[3] == (str,)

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
        assert err.args[0] == "Invalid dict item"
        assert err.args[1] == v._conjoined[1]
        assert err.args[2] is None
        assert err.args[3] == "sex"

        original_err = err.args[4]
        assert original_err.args[0] == "Value is not one of enabled"
        assert original_err.args[1] == sex_validator
        assert original_err.args[2] is None
        assert original_err.args[3] == ("male", "female")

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
