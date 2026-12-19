import datetime
import typing as t
from decimal import Decimal
from unittest import TestCase

import validation
import validation.presets as vp

if t.TYPE_CHECKING:
    ...


# name of the preset, a valid value, a value of another type
TYPE_PRESETS: tuple[tuple[str, t.Any, t.Any], ...] = (
    ("bool", True, "not-bool"),
    ("int", 1, "not-int"),
    ("float", 1.0, "not-float"),
    ("decimal", Decimal("1.0"), "not-decimal"),
    ("str", "str", 1),
    ("date", datetime.date.today(), "not-date"),
    ("time", datetime.time.min, "not-time"),
    ("datetime", datetime.datetime.now(), "not-datetime"),
    ("tuple", (True, 1, "test"), "not-tuple"),
    ("list", ["test"], "not-list"),
    ("set", {"test"}, "not-set"),
    ("dict", {"test": 1}, "not-dict"),
)


def base_of(name: str) -> t.Any:
    return getattr(vp, f"{name}_type_validator")


def opt_of(name: str) -> t.Any:
    return getattr(vp, f"opt_{name}_type_validator")


class PresetsTestCase(TestCase):

    def test_none_validator(self):
        v = vp.none_validator
        v(None)

        with self.assertRaises(ValueError) as err_cm:
            vp.none_validator(True)
        self.assertEqual(err_cm.exception.args, ("NONE", v, True))

        iv = ~v
        iv(1)

        with self.assertRaises(ValueError) as err_cm:
            iv(None)
        self.assertEqual(err_cm.exception.args, ("INVERTED", iv, None))

    def test_type_preset_fails_with_its_type_code(self):
        v = vp.int_type_validator

        with self.assertRaises(ValueError) as err_cm:
            v("not-int")
        self.assertEqual(err_cm.exception.args, ("TYPE", v, "not-int", (int,)))

    def test_every_preset_is_a_validator(self):
        for name in vp.__all__:
            with self.subTest(name=name):
                preset = getattr(vp, name)

                self.assertIsInstance(preset, validation.BaseValidator)
                self.assertTrue(callable(preset))

    def test_a_type_preset_accepts_its_type_and_rejects_others(self):
        for name, valid, invalid in TYPE_PRESETS:
            with self.subTest(name=name):
                v = base_of(name)

                v(valid)
                with self.assertRaises(ValueError) as err_cm:
                    v(invalid)
                self.assertEqual(err_cm.exception.args[0], "TYPE")

    def test_an_inverted_type_preset_swaps_the_outcome(self):
        for name, valid, invalid in TYPE_PRESETS:
            with self.subTest(name=name):
                iv = ~base_of(name)

                iv(invalid)
                with self.assertRaises(ValueError) as err_cm:
                    iv(valid)
                self.assertEqual(err_cm.exception.args[0], "INVERTED")

    def test_an_opt_preset_accepts_none_and_its_type_and_rejects_others(self):
        for name, valid, invalid in TYPE_PRESETS:
            with self.subTest(name=name):
                v = opt_of(name)

                v(valid)
                v(None)
                with self.assertRaises(ValueError) as err_cm:
                    v(invalid)
                err = err_cm.exception
                self.assertEqual(err.args[0], "ANY_OF")
                self.assertEqual(
                    [e.args[0] for e in err.args[3:]], ["TYPE", "NONE"]
                )

    def test_an_inverted_opt_preset_rejects_none_and_its_type(self):
        for name, valid, invalid in TYPE_PRESETS:
            with self.subTest(name=name):
                iv = ~opt_of(name)

                iv(invalid)
                with self.assertRaises(ValueError):
                    iv(valid)
                with self.assertRaises(ValueError):
                    iv(None)

    def test_an_opt_preset_is_made_of_the_shared_base_presets(self):
        for name, _, _ in TYPE_PRESETS:
            with self.subTest(name=name):
                v = opt_of(name)

                self.assertIsInstance(v, validation.AnyOfValidator)
                self.assertEqual(len(v._members), 2)
                self.assertIs(v._members[0], base_of(name))
                self.assertIs(v._members[1], vp.none_validator)

    def test_combining_a_preset_leaves_it_unchanged(self):
        for name, valid, invalid in TYPE_PRESETS:
            with self.subTest(name=name):
                for preset in (base_of(name), opt_of(name)):
                    members = getattr(preset, "_members", None)
                    own_name = preset.own_name

                    preset & validation.SizeValidator(1)
                    preset | vp.none_validator
                    ~preset
                    preset.named("changed")

                    self.assertEqual(preset.own_name, own_name)
                    self.assertEqual(getattr(preset, "_members", None), members)
                    preset(valid)
                    with self.assertRaises(ValueError):
                        preset(invalid)

    def test_a_preset_has_no_mutator(self):
        removed = ("set_final", "invert", "conjoin", "disjoin", "clone")
        for name in vp.__all__:
            with self.subTest(name=name):
                preset = getattr(vp, name)

                present = [n for n in removed if hasattr(preset, n)]
                self.assertEqual(present, [])
