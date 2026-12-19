# Report errors

A failed check raises a plain `ValueError` and builds no text, so a
validator with data that is rejected often stays fast. The report is built
only when you ask for it, by the validator that raised the error:

```python
from validation import DictValidator, ListValidator, StringRegexValidator
from validation.contrib.errors import ViolationBuilder
import validation.presets as vp

validator = DictValidator(
    tags=ListValidator(vp.str_type_validator & StringRegexValidator(r"^[a-z]+$"))
)

try:
    validator({"tags": ["ok", "BAD"]})
except ValueError as err:
    violation = validator.explain(err, ViolationBuilder())
    print(violation.code)  # REGEX
    print(violation.path)  # ('tags', 1)
    print(violation.message)  # Value does not match with regex pattern '^[a-z]+$'
```

Call `explain` on the validator that raised the error, the root of the
check. A valid value never touches it.

## What a violation holds

`ViolationBuilder` returns a `Violation`:

| field | meaning |
|-------|---------|
| `code` | the code of the error: a stable key for clients and translations |
| `rule` | the name of the rule (`type`, `size`, `regex`, `any_of`, `not_<rule>`, the name of a function) |
| `message` | a text for a person |
| `path` | the keys and indexes to the failed item, outermost first |
| `value_type` | the type name of the value; the value itself is never kept |
| `alternatives` | the violations of every variant of a failed `|` |

## Name a rule

`named()` returns a copy with its own rule name. The name goes to the
violations of the validator itself (its check, its inversion, the failure of
all its alternatives); the violations of its members keep their names.

```python
from validation import SizeValidator

length = SizeValidator(3).named("length")
```

## Your own format

A report format is a subclass of `ErrorVisitor`. It has one method for
each kind of failure: `leaf`, `inverted`, `any_of`, `item`, `map_key` and
`foreign`. The validators call them while they decode their own errors, and
a visitor returns whatever it builds: a string, a dict, a list.

```python
from validation import ErrorVisitor

class LinesBuilder(ErrorVisitor[list[str]]):
    def leaf(self, validator, err):
        return [validator.describe(err)]

    def inverted(self, validator, err):
        return ["must not be valid"]

    def any_of(self, validator, err, alternatives):
        return [line for alt in alternatives for line in alt]

    def item(self, validator, key, inner):
        return [f"{key}: {line}" for line in inner]

    def map_key(self, validator, key, inner):
        return [f"key {key!r}: {line}" for line in inner]

    def foreign(self, source, err, value):
        return [str(err)]

try:
    validator({"tags": ["ok", "BAD"]})
except ValueError as err:
    print(validator.explain(err, LinesBuilder()))
```

It prints `["tags: 1: Value does not match with regex pattern '^[a-z]+$'"]`:
the `item` method of the dict adds `tags`, the one of the list adds the
index 1.

## An error of another shape

An error that is not of the shape the library raises (a function that raises
its own `ValueError`, an own exception class) is not wrapped. The visitor
gets it as `foreign`, and `ViolationBuilder` makes a `Violation` with the code
`"FOREIGN"`, the name of the function or the validator as the rule and the
first argument as the message.

The raw error holds the values and the validators in `args`. Explain it
before you log, serialize or pickle it, or the values go with it.
