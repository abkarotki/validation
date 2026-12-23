# Report errors

A failed check raises a plain `ValueError` and builds no text, so a
validator with data that is rejected often stays fast. The report is built
only when you ask for it, by a report builder:

```python
from validation import DictValidator, ListValidator, StringRegexValidator
from validation.contrib.reports import ViolationBuilder
import validation.presets as vp

validator = DictValidator(
    tags=ListValidator(vp.str_type_validator & StringRegexValidator(r"^[a-z]+$"))
)

try:
    validator({"tags": ["ok", "BAD"]})
except ValueError as err:
    violation = ViolationBuilder().visit(err)
    print(violation.code)  # REGEX
    print(violation.path)  # ('tags', 1)
    print(violation.message)  # Value does not match with regex pattern '^[a-z]+$'
```

Give the error to the `visit` of the report builder. A valid value never
touches it.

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

## Report as JSON

`JsonReportBuilder` gives the same data as plain dicts and lists, ready for
`json.dumps`:

```python
import json

from validation.contrib.reports import JsonReportBuilder

try:
    validator({"tags": ["ok", "BAD"]})
except ValueError as err:
    report = JsonReportBuilder().visit(err)
    print(json.dumps(report))
```

It prints (on one line):

```json
{"code": "REGEX", "rule": "regex", "message": "Value does not match with regex pattern '^[a-z]+$'", "value_type": "str", "path": ["tags", 1]}
```

| key | meaning |
|-----|---------|
| `code` | the code of the error |
| `rule` | the name of the rule |
| `message` | a text for a person |
| `value_type` | the type name of the value; the value itself is never kept |
| `path` | a list of the keys and indexes to the failed item, `[]` for a top-level failure |
| `alternatives` | only for a failed `|`: reports of the same shape, one for each variant |

A key of the path that is a `str` or an `int` stays as it is; any other key
(a tuple, a `Decimal`, a `bool`, an enum member) becomes `str(key)`. A
failed key of a map is followed by the marker `"<key>"`.

The checked value is never in the report, with one exception: the message
of a failure that a plain function raised is passed through as it is, so a
function that writes the value into its `ValueError` puts it into the
report.

## Put the report in an OpenAPI document

`violation_schema()` returns the JSON Schema of the report as a dict. Put it
under `components/schemas/Violation` and refer to it from an error response
(OpenAPI 3.1):

```python
import json

from validation.contrib.reports import violation_schema

document = {
    "openapi": "3.1.0",
    "info": {"title": "Users", "version": "1.0.0"},
    "paths": {
        "/users": {
            "post": {
                "responses": {
                    "422": {
                        "description": "The body is not valid",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "$ref": "#/components/schemas/Violation"
                                }
                            }
                        },
                    }
                }
            }
        }
    },
    "components": {"schemas": {"Violation": violation_schema()}},
}
print(json.dumps(document, indent=2))
```

If the schema lives elsewhere, give its place: `violation_schema(ref=...)`
sets the reference that the `alternatives` use for the recursion.

## Your own format

A report format is a subclass of `ReportBuilder` (see the reference), which
walks the error and calls a hook for each kind of failure, or, for full
control, of `ErrorVisitor`
(`validation.contrib.reports.interfaces`). It has one method for each kind
of failure: `visit_leaf`, `visit_not`, `visit_any_of`, `visit_tuple`,
`visit_collection`, `visit_map`, `visit_dict` and `visit_foreign`
(`visit_custom` is for a custom structural validator and falls back to
`visit_leaf`). The validator of the failed check calls the method of its
kind with the error; the report builder decodes the error, reads the
children through the public attributes of the validator and calls `visit`
for the inner error. It returns whatever it builds: a string, a dict, a list.

```python
from validation.contrib.reports.interfaces import ErrorVisitor

class LinesBuilder(ErrorVisitor[list[str]]):
    def visit_leaf(self, validator, err):
        return [validator.describe(err)]

    def visit_not(self, validator, err):
        return ["must not be valid"]

    def visit_any_of(self, validator, err):
        value = err.args[2]
        return [
            line
            for member, inner in zip(validator.members, err.args[3:])
            for line in self.visit(inner, source=member, value=value)
        ]

    def visit_collection(self, validator, err):
        _, _, item, index, inner = err.args
        inner_lines = self.visit(inner, source=validator.validator, value=item)
        return [f"{index}: {line}" for line in inner_lines]

    def visit_dict(self, validator, err):
        _, _, item, key, inner = err.args
        source = validator.items_validators[key]
        return [f"{key}: {line}" for line in self.visit(inner, source, item)]

    def visit_foreign(self, source, err, value):
        return [str(err)]

try:
    validator({"tags": ["ok", "BAD"]})
except ValueError as err:
    print(LinesBuilder().visit(err))
```

It prints `["tags: 1: Value does not match with regex pattern '^[a-z]+$'"]`:
`visit_dict` adds `tags` and `visit_collection` adds the index 1. A builder
that meets a kind it does not override raises `NotImplementedError`.

## An error of another shape

An error that is not of the shape the library raises (a function that raises
its own `ValueError`, an own exception class) is not wrapped. The report
builder gets it in `visit_foreign`, and `ViolationBuilder` makes a `Violation` with the code
`"FOREIGN"`, the name of the function or the validator as the rule and the
first argument as the message.

The raw error holds the values and the validators in `args`. Build the report
before you log, serialize or pickle it, or the values go with it.
