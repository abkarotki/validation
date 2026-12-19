# Tutorial: your first validators

In this tutorial you build a validator of a user profile, step by step:
a number, a string, a list, a whole dict, an optional value, your own
function and, at the end, a readable report of what went wrong. Every step
adds a few lines to one script; run the script after each step and you see
what it gives.

A validator is an object you call with a value. It returns nothing when the
value is valid and raises `ValueError` when it is not.

## 1. Install

You need Python 3.13 or newer. Create a virtual environment and install the
package into it:

```bash
python -m venv .venv
. .venv/bin/activate
pip install ak-validation
```

Create an empty file `profile.py` in the same directory. You add every step
below to the end of this file and run it with:

```bash
python profile.py
```

## 2. A number

`NumericValidator` checks that a number is in a range. The bounds are
excluded unless you include them. Put this in `profile.py`:

```python
from validation import NumericValidator

age = NumericValidator(min=0, is_min_included=True, max=150, is_max_included=True)

age(30)  # valid: nothing happens
try:
    age(-1)
except ValueError:
    print("age -1 is rejected")
```

Run the script. It prints:

```text
age -1 is rejected
```

`age(30)` returns quietly. A check that fails raises `ValueError`; that is
the whole contract.

## 3. Combine checks

`NumericValidator` does not know what a number is: `age("x")` would fail
with a `TypeError` of the comparison. Add the check of the type with the
validator of the presets and join the two with `&`:

```python
import validation.presets as vp

age = vp.int_type_validator & age

age(30)  # valid
for value in ("x", 200):
    try:
        age(value)
    except ValueError:
        print(f"age {value!r} is rejected")
```

It prints:

```text
age 'x' is rejected
age 200 is rejected
```

`a & b` is a new validator that runs `a`, then `b`, and stops at the first
failure; the type is checked before the range, so the range never sees a
string. `vp` holds the ready-made validators for every common type
(`int_type_validator`, `str_type_validator`, ...).

## 4. A string

Strings have their own checks: `SizeRangeValidator` for the length and
`StringRegexValidator` for the pattern. Note that the maximum comes first:

```python
from validation import SizeRangeValidator, StringRegexValidator

login = (
    vp.str_type_validator
    & SizeRangeValidator(16, min=3)
    & StringRegexValidator(r"^[a-z0-9_]+$")
)

login("john_1")  # valid
for value in ("jo", "John"):
    try:
        login(value)
    except ValueError:
        print(f"login {value!r} is rejected")
```

It prints:

```text
login 'jo' is rejected
login 'John' is rejected
```

## 5. A list

`ListValidator` takes the validator of an item and, if you want, the
validator of the size. Tags are short lowercase words, at most five of them:

```python
from validation import ListValidator

tags = ListValidator(
    vp.str_type_validator & StringRegexValidator(r"^[a-z]+$"),
    size_validator=SizeRangeValidator(5),
)

tags(["python", "validation"])  # valid
try:
    tags(["python", "Validation"])
except ValueError:
    print("the second tag is rejected")
```

It prints:

```text
the second tag is rejected
```

`SetValidator` is the same for a set, `TupleValidator` takes one validator
per position and `MapValidator` takes the validators of the keys and the
values.

## 6. A dict

`DictValidator` takes the validator of every field by name. Put the pieces
you built together, and add an e-mail that may be missing: wrap its
validator in `OptionalKey`.

```python
from validation import DictValidator, OptionalKey

profile = DictValidator(
    login=login,
    age=age,
    tags=tags,
    email=OptionalKey(vp.opt_str_type_validator),
)

profile({"login": "john_1", "age": 30, "tags": ["python"], "email": None})  # valid
profile({"login": "john_1", "age": 30, "tags": []})  # valid: no email
try:
    profile({"login": "john_1", "age": -1, "tags": []})
except ValueError:
    print("the profile is rejected")
```

It prints:

```text
the profile is rejected
```

A field the dict does not have fails with the code `DICT_MISSING_KEY`, unless
its validator is wrapped in `OptionalKey`: `email` may be missing, a missing
`age` fails. A key that is present is always checked, `None` included
(`opt_str_type_validator` accepts it). Fields the validator does not know are
not checked.

## 7. Your own function

Any function that takes the value and raises `ValueError` when the value is
invalid is a validator too. Join it with the others:

```python
def is_titled(value: str):
    if value != value.title():
        raise ValueError("not titled")

name = vp.str_type_validator & SizeRangeValidator(30, min=1) & is_titled

name("Adam")  # valid
try:
    name("bob")
except ValueError:
    print("bob is rejected")
```

It prints:

```text
bob is rejected
```

## 8. A report

The error a validator raises is cheap: it carries the codes and the
objects, not a text. When you need a report, ask for it. Wrap the check
in `try` and give the error to `explain`:

```python
from validation.contrib.errors import ViolationBuilder

try:
    profile({"login": "john_1", "age": 30, "tags": ["python", "Validation"]})
except ValueError as err:
    violation = profile.explain(err, ViolationBuilder())
    print(violation.code)
    print(violation.path)
    print(violation.message)
```

It prints:

```text
REGEX
('tags', 1)
Value does not match with regex pattern '^[a-z]+$'
```

`path` leads to the failed item: the field `tags`, the item with the index
1. `code` and `rule` tell what failed, `message` tells it in words.

## What next

- [Combine validators](how-to/combine.md): `|`, `~`, the order of the checks.
- [Write a custom validator](how-to/custom-validators.md).
- [Report errors](how-to/report-errors.md): your own format of a report.
- [Validate from a dataclass](how-to/from-dataclass.md): a contract as a
  dataclass.
- [Reference](reference.md) lists every validator.
