# Validation

[![CI](https://github.com/abkarotki/validation/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/abkarotki/validation/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/ak-validation)](https://pypi.org/project/ak-validation/)
[![Python](https://img.shields.io/pypi/pyversions/ak-validation)](https://pypi.org/project/ak-validation/)
[![License](https://img.shields.io/pypi/l/ak-validation)](https://github.com/abkarotki/validation/blob/main/LICENSE)

Composable data validators for Python, fast enough to be compared with
pydantic and jsonschema.

- Use the ready-made validators: numbers, strings, types, sets of values,
  tuples, lists, sets, maps and dicts.
- Write your own and combine all of them with `&`, `|` and `~`.
- Mix in plain functions and third-party validators.

## Install

```bash
pip install ak-validation
```

## Example

```python
from validation import DictValidator, NumericValidator, StringRegexValidator
import validation.presets as vp

user = DictValidator(
    login=vp.str_type_validator & StringRegexValidator(r"^[a-z0-9_]+$"),
    age=vp.int_type_validator & NumericValidator(min=0, is_min_included=True),
)

user({"login": "john_1", "age": 30})  # ok
user({"login": "John", "age": 30})  # raises ValueError
```

## Documentation

- [Tutorial](https://github.com/abkarotki/validation/blob/main/docs/tutorial.md)
- How-to: [combine validators](https://github.com/abkarotki/validation/blob/main/docs/how-to/combine.md),
  [write a custom validator](https://github.com/abkarotki/validation/blob/main/docs/how-to/custom-validators.md),
  [report errors](https://github.com/abkarotki/validation/blob/main/docs/how-to/report-errors.md)
- [Reference](https://github.com/abkarotki/validation/blob/main/docs/reference.md)
- [Explanation](https://github.com/abkarotki/validation/blob/main/docs/explanation.md)
- [Performance](https://github.com/abkarotki/validation/blob/main/docs/performance.md)

Contributing: [docs/contributing.md](https://github.com/abkarotki/validation/blob/main/docs/contributing.md).
