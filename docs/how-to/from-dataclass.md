# Validate from a dataclass

A dataclass can be the contract: `from_dataclass` builds the validator of a
dict from its fields. The types give the checks, `Annotated` adds your own.

```python
import dataclasses
import typing as t

from validation import NumericValidator
from validation.contrib.builders import from_dataclass
from validation.contrib.errors import ViolationBuilder

Port = t.Annotated[int, NumericValidator(min=1, is_min_included=True)]


@dataclasses.dataclass
class Server:
    host: str
    port: Port
    tags: list[str] = dataclasses.field(default_factory=list)


validator = from_dataclass(Server)

validator({"host": "example.com", "port": 8080})

try:
    validator({"host": "example.com", "port": 0})
except ValueError as err:
    violation = validator.explain(err, ViolationBuilder())
    print(violation.code)  # RANGE
    print(violation.path)  # ('port',)
```

The validators of `Annotated` run in order after the check of the type; a
failed type is reported before them. Metadata that is not callable is
ignored.

## Nested dataclasses and defaults

A field that is a dataclass is checked as a nested dict, and the path of a
report goes through it. A field with a `default` or a `default_factory` may
be missing from the dict; when it is present it is checked, `None` included.
A missing field without a default fails with `DICT_MISSING_KEY`, even when
its type allows `None`.

```python
import dataclasses

from validation.contrib.builders import from_dataclass
from validation.contrib.errors import ViolationBuilder


@dataclasses.dataclass
class Inner:
    port: int
    host: str = "localhost"


@dataclasses.dataclass
class Outer:
    name: str
    inner: Inner


validator = from_dataclass(Outer)
validator({"name": "n", "inner": {"port": 1}})

try:
    validator({"name": "n", "inner": {"port": "x"}})
except ValueError as err:
    print(validator.explain(err, ViolationBuilder()).path)  # ('inner', 'port')
```

## Things to know

- The validator checks a dict and builds no object; an instance of the
  dataclass is not accepted.
- A `float` field needs `1.0`: the check is a literal `isinstance`, so `1`
  fails. A `bool` passes an `int` field, as `bool` is a subclass of `int`.
- `Annotated[int | None, v]` hands `None` to `v`, so write
  `Annotated[int, v] | None` for a validator that never sees `None`.
- A validator in `Annotated[int | None, v]` gets `None`, and most validators
  then raise `TypeError`, not `ValueError`: write `Annotated[int, v] | None`.
- `Literal` compares by equality, as `ValuesSetValidator` does:
  `Literal[1]` accepts `True`.
- An unsupported type (`frozenset`, a custom class) or a dataclass that
  refers to itself raises `TypeError` when the validator is built. The
  [reference](../reference.md) lists the supported types.
