# Combine validators

Python's logical operators build a new validator out of ready ones:

```python
import validation.presets as vp
from validation import NumericValidator, TypesValidator

# AND: an int that is not negative
count = vp.int_type_validator & NumericValidator(min=0, is_min_included=True)

# OR: none, or an int, or a float
number_or_none = vp.none_validator | vp.int_type_validator | vp.float_type_validator

# NOT: anything but a string
not_a_string = ~vp.str_type_validator

# several at once
value = (vp.int_type_validator & count) | ~vp.none_validator
```

The operators follow Python's precedence: `~` binds tighter than `&`, and
`&` tighter than `|`. `~a & b` is `(~a) & b`, and `(a | b) & c` checks `c`
after either of `a` and `b`.

`&`, `|` and `~` return a new validator and leave their operands as they
are: a validator never changes after it is built, the validators of
`validation.presets` included. They build small nodes (`AllOfValidator`,
`AnyOfValidator`, `NotValidator`) that hold the operands themselves, not
copies, so one validator can sit in any number of combinations.

To give a long chain at once, pass every item to the constructor instead of
combining them one by one:

```python
from validation import AllOfValidator, AnyOfValidator

opt_number = AnyOfValidator(
    vp.none_validator, vp.int_type_validator, vp.float_type_validator
)
strict_count = AllOfValidator(
    vp.int_type_validator,
    NumericValidator(min=0, is_min_included=True),
    NumericValidator(max=100),
)

opt_number(None)  # valid
opt_number(3.14)  # valid
strict_count(42)  # valid
```

A plain function is a member too, as long as it raises `ValueError`:

```python
from validation import SizeRangeValidator

def is_titled(value: str):
    if value != value.title():
        raise ValueError("not titled")

titled = SizeRangeValidator(20, min=1) & is_titled
titled("Adam")  # valid
```

The function may stand on either side: `is_titled & vp.str_type_validator`
works too, and the function runs first, so it must cope with whatever
value comes (put the type check on the left of the function). The type
checker takes the input type of the function: `titled` above accepts a
`str`.

## The order of the checks

`a & b & c | d | e` is applied like this:

1. `a`, `b` and `c` run in the order they are written. If all pass, the
   value is valid and `d` and `e` are never looked at.
2. If one of them fails, `d` and `e` run in the order they are written. The
   first one that passes makes the value valid.
3. If none passes, the validator raises one error that holds the failures
   of every try.

Without a `|` the first failure of the `&` chain is the error.

## Make it fast

- Put the cheap checks before the heavy ones. For a list of dicts, check the
  size of the list first (`SizeRangeValidator`) and its items after it
  (`ListValidator(DictValidator(...))`).
- Put the likelier variant of a `|` first.
- Measure a combination of your own before you rely on it: it can be
  several times slower than a validator that checks the same directly.
