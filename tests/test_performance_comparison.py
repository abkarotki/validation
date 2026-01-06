import logging
import time
import typing as t
from unittest import TestCase

from validation import (
    ListValidator,
    NumericValidator,
    SizeRangeValidator,
    TupleValidator,
    TypesValidator,
)
from validation.presets import (
    bool_type_validator,
    float_type_validator,
    int_type_validator,
    str_type_validator,
)

if t.TYPE_CHECKING:
    ...


class ScenarioOneTestCase(TestCase):
    CHECKS_NUMBER = 100
    RETRIES_NUMBER = 100

    _v_logger: "logging.Logger"
    _v_logger_original_level: int

    @classmethod
    def setUpClass(cls):
        cls._v_logger = logging.getLogger("validation")
        cls._v_logger_original_level = cls._v_logger.getEffectiveLevel()
        cls._v_logger.setLevel(logging.CRITICAL)

    @classmethod
    def tearDownClass(cls):
        cls._v_logger.setLevel(cls._v_logger_original_level)

    def _func_validator(self, value: t.Any):
        def _v(value: t.Any):
            if not isinstance(value, (int, float)):
                raise ValueError("not a number", value, _v)

        started_at = time.time()
        for _ in range(self.CHECKS_NUMBER):
            try:
                _v(value)
            except ValueError:
                ...
        return time.time() - started_at

    def _func2_validator(self, value: t.Any):
        def _v(value: t.Any):
            if isinstance(value, int):
                return
            elif isinstance(value, float):
                return
            else:
                raise ValueError("not a number", value, _v)

        started_at = time.time()
        for _ in range(self.CHECKS_NUMBER):
            try:
                _v(value)
            except ValueError:
                ...
        return time.time() - started_at

    def _single_typed_validator(self, value: t.Any) -> float:
        _v: "TypesValidator" = TypesValidator(int, float)
        started_at = time.time()
        for _ in range(self.CHECKS_NUMBER):
            try:
                _v(value)
            except ValueError:
                ...
        return time.time() - started_at

    def _disjoined_typed_validators(self, value: t.Any) -> float:
        _v = int_type_validator.clone()
        _v.disjoin(float_type_validator)
        started_at = time.time()
        for _ in range(self.CHECKS_NUMBER):
            try:
                _v(value)
            except ValueError:
                ...
        return time.time() - started_at

    def _disjoined_typed_validators2(self, value: t.Any) -> float:
        _v = float_type_validator.clone()
        _v.disjoin(int_type_validator)
        started_at = time.time()
        for _ in range(self.CHECKS_NUMBER):
            try:
                _v(value)
            except ValueError:
                ...
        return time.time() - started_at

    def _run_validators(
        self, name: str, value: t.Any
    ) -> tuple[float, float, float, float]:
        func_exec_time = 0
        func2_exec_time = 0
        v_exec_time = 0
        dv_exec_time = 0
        dv2_exec_time = 0

        for i in range(self.RETRIES_NUMBER):
            func_exec_time += self._func_validator(value)
            func2_exec_time += self._func2_validator(value)
            v_exec_time += self._single_typed_validator(value)
            dv_exec_time += self._disjoined_typed_validators(value)
            dv2_exec_time += self._disjoined_typed_validators2(value)

        func2_exec_coef = func2_exec_time / func_exec_time
        v_exec_coef = v_exec_time / func_exec_time
        dv_exec_coef = dv_exec_time / func_exec_time
        dv2_exec_coef = dv2_exec_time / func_exec_time

        print(
            f"scenario: {name}. coefficients: {func2_exec_coef}, {v_exec_coef}, "
            f"{dv_exec_coef}, {dv2_exec_coef}"
        )

        return func2_exec_coef, v_exec_coef, dv_exec_coef, dv2_exec_coef

    def test_comparison_positive_int_flow(self):
        value = 12

        func2_exec_coef, v_exec_coef, dv_exec_coef, dv2_exec_coef = (
            self._run_validators("positive int", value)
        )

        assert func2_exec_coef < 1.0, func2_exec_coef
        assert v_exec_coef < 4.0, v_exec_coef
        assert dv_exec_coef < 4.0, dv_exec_coef
        assert dv2_exec_coef < 20.0, dv2_exec_coef

    def test_comparison_positive_float_flow(self):
        value = 12.34

        func2_exec_coef, v_exec_coef, dv_exec_coef, dv2_exec_coef = (
            self._run_validators("positive float", value)
        )

        assert func2_exec_coef < 1.0, func2_exec_coef
        assert v_exec_coef < 4.0, v_exec_coef
        assert dv_exec_coef < 20.0, dv_exec_coef
        assert dv2_exec_coef < 4.0, dv2_exec_coef

    def test_comparison_negative_flow(self):
        value = "12.34"

        func2_exec_coef, v_exec_coef, dv_exec_coef, dv2_exec_coef = (
            self._run_validators("negative", value)
        )

        assert func2_exec_coef < 1.0, func2_exec_coef
        assert v_exec_coef < 4.0, v_exec_coef
        assert dv_exec_coef < 20.0, dv_exec_coef
        assert dv2_exec_coef < 20.0, dv2_exec_coef


class ScenarioTwoTestCase(TestCase):
    CHECKS_NUMBER = 100
    RETRIES_NUMBER = 100

    _v_logger: "logging.Logger"
    _v_logger_original_level: int

    @classmethod
    def setUpClass(cls):
        cls._v_logger = logging.getLogger("validation")
        cls._v_logger_original_level = cls._v_logger.getEffectiveLevel()
        cls._v_logger.setLevel(logging.CRITICAL)

    @classmethod
    def tearDownClass(cls):
        cls._v_logger.setLevel(cls._v_logger_original_level)

    def _func_validator(self, value: t.Any) -> float:
        def _v(value: t.Any):
            if not isinstance(value, list):
                raise ValueError("Value is not a list", value, _v)

            if not (3 <= len(value) <= 5):
                raise ValueError("Invalid value size", value, _v)

            for ind, item in enumerate(value):
                if not isinstance(item, tuple):
                    raise ValueError("Value item is not a tuple", item, _v, ind)
                if len(item) != 3:
                    raise ValueError("Invalid value item length", item, _v, ind)
                i0 = item[0]
                if not isinstance(i0, bool):
                    raise ValueError(
                        "Value item 0 is not a boolean", i0, _v, ind, 0
                    )
                i1 = item[1]
                if not isinstance(i1, int):
                    raise ValueError(
                        "Value item 1 is not an integer", i1, _v, ind, 1
                    )
                if not (1 < i1 < 10):
                    raise ValueError(
                        "Value item 1 is not between 0 and 10", i1, _v, ind, 1
                    )
                i2 = item[2]
                if not isinstance(i2, str):
                    raise ValueError(
                        "Value item 2 is not a string", i2, _v, ind, 2
                    )
                if not (10 <= len(i2) <= 20):
                    raise ValueError(
                        "Invalid value item 2 is not between 0 and 10",
                        i2,
                        _v,
                        ind,
                        2,
                    )

        started_at = time.time()
        for _ in range(self.CHECKS_NUMBER):
            try:
                _v(value)
            except ValueError:
                ...
        return time.time() - started_at

    def _custom_validator(self, value: t.Any):
        _v = ListValidator(
            item_validator=TupleValidator(
                bool_type_validator,
                int_type_validator.clone()
                & NumericValidator(min_value=1, max_value=10),
                str_type_validator.clone()
                & SizeRangeValidator(min_size=10, max_size=20),
            )
        ) & SizeRangeValidator(min_size=3, max_size=5)

        started_at = time.time()
        for _ in range(self.CHECKS_NUMBER):
            try:
                _v(value)
            except ValueError:
                ...
        return time.time() - started_at

    def _run_validators(self, name: str, value: t.Any) -> tuple[float]:
        func_exec_time = 0
        v_exec_time = 0

        for i in range(self.RETRIES_NUMBER):
            func_exec_time += self._func_validator(value)
            v_exec_time += self._custom_validator(value)

        v_exec_coef = v_exec_time / func_exec_time

        print(f"scenario: {name}. coefficients: {v_exec_coef}")

        return (v_exec_coef,)

    def test_comparison_positive_flow(self):
        value = [
            (True, 5, "qwertyuiop[]"),
            (False, 3, "asdfghjkl;'"),
            (True, 7, "zxcvbnm,./"),
            (False, 5, "qazwsxedcrfvtgb"),
        ]
        (v_exec_coef,) = self._run_validators("positive", value)
        assert v_exec_coef < 20.0, v_exec_coef

    def test_comparison_negative_flow(self):
        value = [
            (True, 5, "qwertyuiop[]"),
            (False, 3, "asdfghjkl;'"),
            (True, 7, "zxcvbnm,./"),
            (False, 5, "wrong"),
        ]
        (v_exec_coef,) = self._run_validators("negative", value)
        assert v_exec_coef < 20.0, v_exec_coef
