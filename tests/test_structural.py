import typing as t
from unittest import TestCase

from validation import (
    TupleValidator,
    bool_type_validator,
    int_type_validator,
    str_type_validator,
)

if t.TYPE_CHECKING:
    ...


class TupleValidatorTestCase(TestCase):
    def test_basic_flow(self):
        v = TupleValidator[tuple[bool, int, str]](
            bool_type_validator, int_type_validator, str_type_validator
        )
        v((True, 1, "test"))

        with self.assertRaises(ValueError) as err_cm:
            v((True, 1, 1.0))
        err_wr = err_cm.exception
        err = err_wr.args[0].args[0].args[0]
        assert err.args[0] == "Type of value is not one of str"
        assert err.args[1] == 1.0

        iv = ~v
        iv(True)

        with self.assertRaises(ValueError) as err_cm:
            iv((True, 1, "test"))
        err_wr = err_cm.exception
        err = err_wr.args[0]
