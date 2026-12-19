from __future__ import annotations

import pickle
import typing as t
from unittest import TestCase

import validation
import validation.presets as vp
from validation import (
    AllOfValidator,
    AnyOfValidator,
    BaseValidator,
    NoneValidator,
    NumericValidator,
    SizeRangeValidator,
    SizeValidator,
    StringRegexValidator,
    TypesValidator,
    ValidatorType,
    ValuesSetValidator,
)


def is_titled(value: str) -> None:
    if not value.istitle():
        raise ValueError("NOT_TITLED", value)


def is_positive(value: int) -> None:
    if value <= 0:
        raise ValueError("NOT_POSITIVE", value)


def accepts_any(validator: ValidatorType, value: t.Any) -> None:
    validator(value)


def accepts_str(validator: ValidatorType[str], value: str) -> None:
    validator(value)


class ValidatorTypeAliasTest(TestCase):
    def test_a_parametrized_alias_is_a_callable_of_the_value_type(self):
        alias = ValidatorType[str]

        self.assertIs(
            t.get_origin(alias), t.get_origin(t.Callable[[str], None])
        )
        self.assertEqual(t.get_args(alias), ([str], type(None)))

    def test_a_bare_alias_is_a_callable_of_any(self):
        def check(value: t.Any) -> None: ...

        accepts_any(check, 5)
        accepts_any(vp.str_type_validator, "a")
        accepts_any(SizeValidator(1), "a")

    def test_a_validator_fits_an_annotation_of_its_value_type(self):
        regex_validator: ValidatorType[str] = StringRegexValidator(r"a")
        size_validator: ValidatorType[str] = SizeValidator(3)
        any_validator: ValidatorType[str] = vp.str_type_validator

        accepts_str(regex_validator, "a")
        accepts_str(size_validator, "abc")
        accepts_str(any_validator, "a")
        accepts_str(is_titled, "Abc")


class LeafInputTypesTest(TestCase):
    def test_leaves_check_their_input_type_by_the_checker(self):
        types: BaseValidator[t.Any] = TypesValidator(str)
        none: BaseValidator[t.Any] = NoneValidator()
        size: BaseValidator[t.Sized] = SizeValidator(1)
        size_range: BaseValidator[t.Sized] = SizeRangeValidator(max=3)
        regex: BaseValidator[str] = StringRegexValidator(r"x")
        numeric: BaseValidator[int] = NumericValidator[int](min=0)
        values: BaseValidator[str] = ValuesSetValidator("a", "b")
        structural: BaseValidator[t.Any] = validation.ListValidator(types)

        for validator in (
            types,
            none,
            size,
            size_range,
            regex,
            numeric,
            values,
        ):
            self.assertIsInstance(validator, BaseValidator)
        self.assertIsInstance(structural, BaseValidator)

    def test_a_str_regex_validator_rejects_an_int_by_the_checker(self):
        regex = StringRegexValidator(r"x")

        with self.assertRaises(TypeError):
            regex(5)  # type: ignore[arg-type]  # the checker rejects it too

    def test_a_numeric_validator_rejects_a_str_by_the_checker(self):
        numeric = NumericValidator(min=0)

        with self.assertRaises(TypeError):
            numeric("x")  # type: ignore[arg-type]  # the checker rejects it too

    def test_the_same_calls_pass_the_checker_through_any(self):
        regex = StringRegexValidator(r"x")
        numeric = NumericValidator(min=0)
        raw_int: t.Any = 5
        raw_str: t.Any = "x"

        with self.assertRaises(TypeError):
            regex(raw_int)
        with self.assertRaises(TypeError):
            numeric(raw_str)

    def test_a_str_validator_rejects_an_int_by_the_checker(self):
        validator: BaseValidator[str] = StringRegexValidator(r"x")

        with self.assertRaises(TypeError):
            validator(5)  # type: ignore[arg-type]  # str only


class OperatorInferenceTest(TestCase):
    def test_all_of_with_a_type_check_on_the_left_is_any(self):
        combined = (
            vp.str_type_validator
            & SizeValidator(1)
            & StringRegexValidator(r"a")
        )

        t.assert_type(combined, AllOfValidator[t.Any])
        with self.assertRaises(ValueError):
            combined(5)

    def test_all_of_of_size_and_regex_is_str(self):
        combined = SizeValidator(1) & StringRegexValidator(r"a")

        t.assert_type(combined, AllOfValidator[str])
        combined("a")

    def test_all_of_with_a_type_check_on_the_right_is_str(self):
        combined = StringRegexValidator(r"a") & vp.str_type_validator

        t.assert_type(combined, AllOfValidator[str])
        combined("a")

    def test_any_of_of_two_any_validators_is_any(self):
        combined = vp.str_type_validator | vp.none_validator

        t.assert_type(combined, AnyOfValidator[t.Any])
        combined(None)

    def test_any_of_with_a_regex_on_the_left_is_str(self):
        combined = StringRegexValidator(r"a") | vp.str_type_validator

        t.assert_type(combined, AnyOfValidator[str])
        combined("a")

    def test_an_inverted_validator_keeps_the_value_type(self):
        inverted = ~StringRegexValidator(r"a")

        t.assert_type(inverted, BaseValidator[str])
        inverted("b")

    def test_named_keeps_the_exact_type(self):
        regex = StringRegexValidator(r"a")
        combined = SizeValidator(1) & regex

        t.assert_type(regex.named("x"), StringRegexValidator)
        t.assert_type(combined.named("y"), AllOfValidator[str])

    def test_the_constructor_of_all_of_infers_the_strict_type(self):
        combined = AllOfValidator(
            vp.str_type_validator, StringRegexValidator(r"a")
        )

        t.assert_type(combined, AllOfValidator[str])
        combined("a")

    def test_a_typed_function_on_the_right_is_accepted(self):
        combined = vp.str_type_validator & is_titled

        t.assert_type(combined, AllOfValidator[t.Any])
        combined("Title")
        with self.assertRaises(ValueError):
            combined("not titled")

    def test_a_typed_function_on_the_left_is_accepted(self):
        combined = is_titled & vp.str_type_validator

        t.assert_type(combined, AllOfValidator[t.Any])
        combined("Title")
        with self.assertRaises(ValueError):
            combined("not titled")

    def test_a_sized_validator_and_a_str_function_is_str(self):
        combined = SizeValidator(1) & is_titled

        t.assert_type(combined, AllOfValidator[str])
        combined("A")
        with self.assertRaises(ValueError):
            combined("ab")

    def test_a_str_function_and_a_sized_validator_is_str(self):
        combined = is_titled & SizeValidator(1)

        t.assert_type(combined, AllOfValidator[str])
        combined("A")
        with self.assertRaises(ValueError):
            combined("a")

    def test_a_sized_validator_or_a_str_function_is_str(self):
        combined = SizeValidator(1) | is_titled

        t.assert_type(combined, AnyOfValidator[str])
        combined("Ab")
        with self.assertRaises(ValueError):
            combined("ab")

    def test_the_how_to_example_is_str(self):
        titled = SizeRangeValidator(20, min=1) & is_titled

        t.assert_type(titled, AllOfValidator[str])
        titled("Title")
        with self.assertRaises(ValueError):
            titled("not titled")

    def test_a_str_validator_and_an_int_validator_are_rejected_by_the_checker(
        self,
    ):
        regex = StringRegexValidator(r"a")
        numeric = NumericValidator[int](min=0)

        regex & is_positive  # type: ignore[operator]
        is_positive & regex  # type: ignore[operator]
        regex | is_positive  # type: ignore[operator]
        is_positive | regex  # type: ignore[operator]
        regex & numeric  # type: ignore[operator]
        numeric & regex  # type: ignore[operator]
        regex | numeric  # type: ignore[operator]
        numeric | regex  # type: ignore[operator]

    def test_a_combined_str_validator_rejects_an_int_by_the_checker(self):
        combined = SizeValidator(1) & StringRegexValidator(r"a")

        with self.assertRaises(TypeError):
            combined(5)  # type: ignore[arg-type]  # str only


class ContravarianceTest(TestCase):
    def test_a_validator_of_any_is_a_validator_of_str(self):
        validator: BaseValidator[str] = vp.str_type_validator
        raw: t.Any = 5

        validator("a")
        with self.assertRaises(ValueError):
            validator(raw)

    def test_a_validator_of_sized_is_a_validator_of_str(self):
        validator: BaseValidator[str] = SizeValidator(1)

        validator("a")

    def test_a_sized_validator_fits_a_typed_variable(self):
        validator: ValidatorType[str] = SizeValidator(1)

        validator("a")
        with self.assertRaises(ValueError):
            validator("ab")


class TypedRuntimeTest(TestCase):
    def test_a_parametrized_numeric_validator_works(self):
        validator = NumericValidator[int](min=0)

        validator(1)
        with self.assertRaises(ValueError):
            validator(-1)

    def test_a_typed_validator_survives_pickle(self):
        validator = StringRegexValidator(r"^a")

        restored = pickle.loads(pickle.dumps(validator))

        restored("abc")
        with self.assertRaises(ValueError):
            restored("b")

    def test_a_typed_combination_survives_pickle(self):
        validator = SizeValidator(1) & StringRegexValidator(r"a")

        restored = pickle.loads(pickle.dumps(validator))

        restored("a")
        with self.assertRaises(ValueError):
            restored("b")

    def test_named_keeps_a_typed_validator_working(self):
        validator = StringRegexValidator(r"^a").named("starts-with-a")

        validator("abc")
        with self.assertRaises(ValueError):
            validator("b")

    def test_a_typed_validator_is_still_an_instance_of_its_class(self):
        self.assertIsInstance(NumericValidator[int](min=0), NumericValidator)

    def test_an_optional_preset_passes_none(self):
        vp.opt_int_type_validator(None)
        vp.opt_int_type_validator(1)

    def test_an_optional_preset_fails_with_any_of(self):
        with self.assertRaises(ValueError) as context:
            vp.opt_int_type_validator("x")

        self.assertEqual(context.exception.args[0], "ANY_OF")
