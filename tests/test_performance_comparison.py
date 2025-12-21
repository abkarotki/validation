import time
import typing as t
from unittest import TestCase

from validation import (
    TypesValidator,
    float_validator,
    int_validator,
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
        v2 = int_validator.clone()
        v2.disjoin(float_validator)
        started_at = time.time()
        for _ in range(checks_number):
            try:
                v2(value)
            except ValueError:
                ...
        return time.time() - started_at

    def _run_func(self, value: t.Any, checks_number: int):
        def check_is_instance_number(value: t.Any):
            if not isinstance(value, (int, float)):
                raise ValueError("not a number")

        started_at = time.time()
        for _ in range(checks_number):
            try:
                check_is_instance_number(value)
            except ValueError:
                ...
        return time.time() - started_at

    def test_comparison_positive_flow(self):
        value = 12.34
        checks_number = 100
        retries_number = 1_000

        v_exec_time = 0
        v2_exec_time = 0
        func_exec_time = 0

        for i in range(retries_number):
            v_exec_time += self._run_v(value, checks_number)
            v2_exec_time += self._run_v2(value, checks_number)
            func_exec_time += self._run_func(value, checks_number)

        v_exec_time = v_exec_time / retries_number / checks_number
        v2_exec_time = v2_exec_time / retries_number / checks_number
        func_exec_time = func_exec_time / retries_number / checks_number

        assert (v_exec_time / func_exec_time) < 4.0
        assert (v2_exec_time / func_exec_time) < 21.0

    def test_comparison_negative_flow(self):
        value = "12.34"
        checks_number = 100
        retries_number = 1_000

        v_exec_time = 0
        v2_exec_time = 0
        func_exec_time = 0

        for i in range(retries_number):
            v_exec_time += self._run_v(value, checks_number)
            v2_exec_time += self._run_v2(value, checks_number)
            func_exec_time += self._run_func(value, checks_number)

        v_exec_time = v_exec_time / retries_number / checks_number
        v2_exec_time = v2_exec_time / retries_number / checks_number
        func_exec_time = func_exec_time / retries_number / checks_number

        assert (v_exec_time / func_exec_time) < 5.0
        assert (v2_exec_time / func_exec_time) < 17.0
