# Write a custom validator

The simplest custom validator is a function that takes the value and raises
`ValueError` when it is invalid; it joins any combination (see
[combine validators](combine.md)). A class is worth it when the validator
has parameters or wants its own report.

Inherit `BaseValueValidator[str]` (the type in brackets is the type of the
value the validator accepts, see
[what the type parameter means](../explanation.md)) and implement
`validate`. Raise
`ValueError(self.ERR_CODE, self, value, *details)`: the code, the validator
itself, the checked value and the parameters of the check.

```python
from validation import BaseValueValidator
from validation.contrib.errors import ViolationBuilder


class HelloWorldValidator(BaseValueValidator[str]):
    _words = ("hello", "world")

    def validate(self, value: str):
        lowered_value = value.lower()
        for word in self._words:
            if word not in lowered_value:
                raise ValueError(self.ERR_CODE, self, value, word)

    def describe(self, err: ValueError) -> str:
        return f"Value does not contain {err.args[3]!r}"


validator = HelloWorldValidator()
validator("Hello, the greatest World!")  # valid
try:
    validator("Goodbye, world")
except ValueError as err:
    violation = validator.explain(err, ViolationBuilder())
    print(violation.code, violation.rule)  # HELLO_WORLD hello_world
    print(violation.message)  # Value does not contain 'hello'
```

- `ERR_CODE` is the class name in `UPPER_SNAKE` without the `_VALIDATOR`
  ending by default (`HelloWorldValidator` is `"HELLO_WORLD"`). Set the class
  attribute to change it. `rule_name` is the code in lower case.
- `describe` returns the text of a report. It gets the error and is called
  only on demand; the default text is the code.
- The codes `"INVERTED"` and `"ANY_OF"` are reserved for the errors of `~`
  and `|`: a class whose `ERR_CODE` equals one of them raises `TypeError` when
  it is defined.

## What the library catches

Only a `ValueError` (or its subclass) takes part in `|`, `~` and `explain`.
An exception of another kind is not caught by `|`, `&` and `~` at all and
propagates as it is.

An error of the shape `(code, self, value, ...)` is reported by your class;
any other error (a `ValueError` of another shape, a subclass with its own
`args`) is reported as foreign. To report your own errors in another way,
override `describe` or `_accept_own(visitor, err)`.

## A validator that holds other validators

A custom structural validator (it runs an inner validator on the items)
raises the inner error inside its own and decodes it through
`explain_error`:

```python
import typing as t

from validation import BaseValueValidator, explain_error


class EveryItemValidator(BaseValueValidator[t.Iterable[t.Any]]):
    def __init__(self, validator):
        self._validator = validator

    def validate(self, value: t.Iterable[t.Any]):
        for index, item in enumerate(value):
            try:
                self._validator(item)
            except ValueError as err:
                raise ValueError(self.ERR_CODE, self, item, index, err) from err

    def _accept_own(self, visitor, err):
        _, _, item, index, inner = err.args
        return visitor.item(
            self, index, explain_error(inner, visitor, self._validator, item)
        )
```

`explain_error(inner, visitor, source, value)` takes the inner error, the
visitor, the validator that ran the inner check and the checked item. It
returns what the visitor builds, or calls `visitor.foreign` for an error of
another shape.
