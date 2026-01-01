import time
import typing as t
from unittest import TestCase

from validation import (
    TypesValidator,
    float_type_validator,
    int_type_validator,
)

if t.TYPE_CHECKING:
    ...


class PerformanceComparisonTestCase(TestCase):

    def _run_v(self, value: t.Any, checks_number: int) -> float:
        v: "TypesValidator" = TypesValidator(int, float)
        started_at = time.time()
        for _ in range(checks_number):
            try:
                v(value)
            except ValueError:
                ...
        return time.time() - started_at

    def _run_v2(self, value: t.Any, checks_number: int) -> float:
        v2 = int_type_validator.clone()
        v2.disjoin(float_type_validator)
        started_at = time.time()
        for _ in range(checks_number):
            try:
                v2(value)
            except ValueError:
                ...
        return time.time() - started_at

    def _run_func(self, value: t.Any, checks_number: int):
        def _check_is_instance_number(value: t.Any):
            if not isinstance(value, (int, float)):
                raise ValueError("not a number")

        started_at = time.time()
        for _ in range(checks_number):
            try:
                _check_is_instance_number(value)
            except ValueError:
                ...
        return time.time() - started_at

    def test_comparison_positive_flow(self):
        value = 12.34
        checks_number = 100
        retries_number = 100

        v_exec_time = 0
        v2_exec_time = 0
        func_exec_time = 0

        for i in range(retries_number):
            v_exec_time += self._run_v(value, checks_number)
            v2_exec_time += self._run_v2(value, checks_number)
            func_exec_time += self._run_func(value, checks_number)

        v_efficiency_coef = v_exec_time / func_exec_time
        v2_efficiency_coef = v2_exec_time / func_exec_time
        assert v_efficiency_coef < 6.0, v_efficiency_coef
        assert v2_efficiency_coef < 24.0, v2_efficiency_coef

    def test_comparison_negative_flow(self):
        value = "12.34"
        checks_number = 100
        retries_number = 100

        v_exec_time = 0
        v2_exec_time = 0
        func_exec_time = 0

        for i in range(retries_number):
            v_exec_time += self._run_v(value, checks_number)
            v2_exec_time += self._run_v2(value, checks_number)
            func_exec_time += self._run_func(value, checks_number)

        v_efficiency_coef = v_exec_time / func_exec_time
        v2_efficiency_coef = v2_exec_time / func_exec_time
        assert v_efficiency_coef < 7.0, v_efficiency_coef
        assert v2_efficiency_coef < 22.0, v2_efficiency_coef
