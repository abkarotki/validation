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

`&`, `|` and `~` return a new validator and leave their operands as they
are. The explicit methods do the same on the validator itself:

- `v.conjoin(a, b)`: add `a` and `b` as `AND`.
- `v.disjoin(a, b)`: add `a` and `b` as `OR`.
- `v.invert()`: turn `v` into its `NOT`.

and so do `&=` and `|=`. Take a `clone()` first when the original must stay
as it is; the validators of `validation.presets` are final and refuse to be
changed:

```python
opt_number = vp.none_validator.clone()
opt_number.disjoin(vp.int_type_validator, vp.float_type_validator)

opt_number(None)  # valid
opt_number(3.14)  # valid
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

## The order of the checks

`a & b & c | d | e` is applied like this:

1. `a`, `b` and `c` run in the order they were added. If all pass, the
   value is valid and `d` and `e` are never looked at.
2. If one of them fails, `d` and `e` run in the order they were added. The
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
