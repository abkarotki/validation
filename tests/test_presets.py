import datetime
import typing as t
from decimal import Decimal
from unittest import TestCase

import validation.presets as vp
from validation import ValidationError

if t.TYPE_CHECKING:
    ...


class PresetsTestCase(TestCase):

    def test_none_validator(self):
        v = vp.none_validator
        v(None)

        with self.assertRaises(ValidationError) as err_cm:
            vp.none_validator(True)
        err = err_cm.exception
        self.assertEqual(err.violation.rule, "none")
        self.assertEqual(err.violation.message, "Value is not None")
        self.assertEqual(err.violation.value_type, "bool")

        iv = ~v
        iv(1)

        with self.assertRaises(ValidationError) as err_cm:
            iv(None)
        err = err_cm.exception
        self.assertEqual(err.violation.rule, "not_none")
        self.assertEqual(err.violation.message, "Inverted validator")
        self.assertEqual(err.violation.value_type, "NoneType")

    def test_bool_validator(self):
        v = vp.bool_type_validator
        v(True)
        v(False)

        with self.assertRaises(ValueError):
            v("not-bool")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv("not_bool")

        with self.assertRaises(ValueError):
            iv(True)

        iv.invert()

    def test_int_type_validator(self):
        v = vp.int_type_validator
        v(1)

        with self.assertRaises(ValueError):
            v("not-int")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv("not_int")
        with self.assertRaises(ValueError):
            iv(1)

        iv.invert()

    def test_float_type_validator(self):
        v = vp.float_type_validator
        v(1.0)

        with self.assertRaises(ValueError):
            v("not-float")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv("not_float")

        with self.assertRaises(ValueError):
            iv(1.0)

        iv.invert()

    def test_decimal_type_validator(self):
        v = vp.decimal_type_validator
        v(Decimal("1.0"))

        with self.assertRaises(ValueError):
            v("not-decimal")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv("not_decimal")

        with self.assertRaises(ValueError):
            iv(Decimal("1.0"))

        iv.invert()

    def test_str_type_validator(self):
        v = vp.str_type_validator
        v("str")

        with self.assertRaises(ValueError):
            v(True)

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv(1)

        with self.assertRaises(ValueError):
            iv("str")

        iv.invert()

    def test_date_type_validator(self):
        v = vp.date_type_validator
        v(datetime.date.today())

        with self.assertRaises(ValueError):
            v("not-date")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv("not_date")

        with self.assertRaises(ValueError):
            iv(datetime.date.today())

        iv.invert()

    def test_time_type_validator(self):
        v = vp.time_type_validator
        v(datetime.time.min)

        with self.assertRaises(ValueError):
            v("not-time")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv("not_time")

        with self.assertRaises(ValueError):
            iv(datetime.time.min)

        iv.invert()

    def test_datetime_type_validator(self):
        v = vp.datetime_type_validator
        v(datetime.datetime.now())

        with self.assertRaises(ValueError):
            v("not-datetime")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv("not_datetime")

        with self.assertRaises(ValueError):
            iv(datetime.datetime.now())

        iv.invert()

    def test_tuple_type_validator(self):
        v = vp.tuple_type_validator
        v(
            (
                True,
                1,
                "test",
            )
        )

        with self.assertRaises(ValueError):
            v("not-tuple")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv([True, 1, "test"])

        with self.assertRaises(ValueError):
            iv((True, 1, "test"))

        iv.invert()

    def test_list_type_validator(self):
        v = vp.list_type_validator
        v(["test"])

        with self.assertRaises(ValueError):
            v("not_list")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv(("test",))

        with self.assertRaises(ValueError):
            iv(["test"])

        iv.invert()

    def test_set_type_validator(self):
        v = vp.set_type_validator
        v({"test"})

        with self.assertRaises(ValueError):
            v("not_set")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv(("test",))

        with self.assertRaises(ValueError):
            iv({"test"})

        iv.invert()

    def test_dict_type_validator(self):
        v = vp.dict_type_validator
        v({"test": 1})

        with self.assertRaises(ValueError):
            v("not_dict")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv([("test", 1)])

        with self.assertRaises(ValueError):
            iv({"test": 1})

        iv.invert()

    def test_opt_bool_type_validator(self):
        v = vp.opt_bool_type_validator
        v(True)
        v(None)

        with self.assertRaises(ValueError):
            v("not-bool")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv("not_bool")

        with self.assertRaises(ValueError):
            iv(True)

        with self.assertRaises(ValueError):
            iv(None)

        iv.invert()

    def test_opt_int_type_validator(self):
        v = vp.opt_int_type_validator
        v(1)
        v(None)

        with self.assertRaises(ValueError):
            v("not-int")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv("not_int")

        with self.assertRaises(ValueError):
            iv(1)

        with self.assertRaises(ValueError):
            iv(None)

        iv.invert()

    def test_opt_float_type_validator(self):
        v = vp.opt_float_type_validator
        v(1.0)
        v(None)

        with self.assertRaises(ValueError):
            v("not-float")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv("not_float")

        with self.assertRaises(ValueError):
            iv(1.0)

        with self.assertRaises(ValueError):
            iv(None)

        iv.invert()

    def test_opt_decimal_type_validator(self):
        v = vp.opt_decimal_type_validator
        v(Decimal("1.0"))
        v(None)

        with self.assertRaises(ValueError):
            v("not-decimal")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv("not_decimal")

        with self.assertRaises(ValueError):
            iv(Decimal("1.0"))

        with self.assertRaises(ValueError):
            iv(None)

        iv.invert()

    def test_opt_str_type_validator(self):
        v = vp.opt_str_type_validator
        v("str")
        v(None)

        with self.assertRaises(ValueError):
            v(True)

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv(1)

        with self.assertRaises(ValueError):
            iv("str")

        with self.assertRaises(ValueError):
            iv(None)

        iv.invert()

    def test_opt_date_type_validator(self):
        v = vp.opt_date_type_validator
        v(datetime.date.today())
        v(None)

        with self.assertRaises(ValueError):
            v("not-date")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv("not_date")

        with self.assertRaises(ValueError):
            iv(datetime.date.today())

        with self.assertRaises(ValueError):
            iv(None)

        iv.invert()

    def test_opt_time_type_validator(self):
        v = vp.opt_time_type_validator
        v(datetime.time.min)
        v(None)

        with self.assertRaises(ValueError):
            v("not-time")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv("not_time")

        with self.assertRaises(ValueError):
            iv(datetime.time.min)

        with self.assertRaises(ValueError):
            iv(None)

        iv.invert()

    def test_opt_datetime_type_validator(self):
        v = vp.opt_datetime_type_validator
        v(datetime.datetime.now())
        v(None)

        with self.assertRaises(ValueError):
            v("not-datetime")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv("not_datetime")

        with self.assertRaises(ValueError):
            iv(datetime.datetime.now())

        with self.assertRaises(ValueError):
            iv(None)

        iv.invert()

    def test_opt_tuple_type_validator(self):
        v = vp.opt_tuple_type_validator
        v((True, 1, "test"))
        v(None)

        with self.assertRaises(ValueError):
            v("not-tuple")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv([True, 1, "test"])

        with self.assertRaises(ValueError):
            iv((True, 1, "test"))

        with self.assertRaises(ValueError):
            iv(None)

        iv.invert()

    def test_opt_list_type_validator(self):
        v = vp.opt_list_type_validator
        v(["test"])
        v(None)

        with self.assertRaises(ValueError):
            v("not_list")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv(("test",))

        with self.assertRaises(ValueError):
            iv(["test"])

        with self.assertRaises(ValueError):
            iv(None)

        iv.invert()

    def test_opt_set_type_validator(self):
        v = vp.opt_set_type_validator
        v({"test"})
        v(None)

        with self.assertRaises(ValueError):
            v("not_set")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv(("test",))

        with self.assertRaises(ValueError):
            iv({"test"})

        with self.assertRaises(ValueError):
            iv(None)

        iv.invert()

    def test_opt_dict_type_validator(self):
        v = vp.opt_dict_type_validator
        v({"test": 1})
        v(None)

        with self.assertRaises(ValueError):
            v("not_dict")

        with self.assertRaises(RuntimeError):
            v.invert()

        iv = ~v
        iv([("test", 1)])

        with self.assertRaises(ValueError):
            iv({"test": 1})

        with self.assertRaises(ValueError):
            iv(None)

        iv.invert()
