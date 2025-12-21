from validation.interfaces import ValueTypeVarfrom validation.interfaces import ValueTypeVar

# Validation

Provides data validation functionality.

## For Consumers

### Installation
Prepare a virtual environment if missed:
```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
```
Install the package:
```bash
pip install --extra-index-url=https://test.pypi.org/simple/validation
```

### Usage
Checking numbers:
```python
from validation import NumericValidator

v1 = NumericValidator(min_value=1, max_value=10)  # (1, 10)
v2 = NumericValidator(
    min_value=20, 
    is_min_value_included=True, 
    max_value=30, 
    is_max_value_included=True
)  # [20m 30]
v3 = NumericValidator(min_value=0, is_min_value_included=True)  # [0, ∞)
v4 = NumericValidator(max_value=0)  # (-∞, 0)

v1(5)  # ok
v1(1)  # error
v1(10) # error

v2(20)  # ok
v2(30)  # ok
```

Checking strings:
```python
from validation import StringLenValidator, StringRegexValidator

v1 = StringLenValidator(15, min_len=1)
v2 = StringRegexValidator(r'^[a-z]+$')

v1("1234567890")  # ok
v1("")  # fail
v2("valid")  # ok
v2("INVALID")  # fail
```

Checking values sets:
```python
from validation import ValuesSetValidator

v = ValuesSetValidator("a", "b", "c")
v("a")  # ok
v("d")  # error
```

Checking types:
```python
from validation import TypesValidator

v_number = TypesValidator(int, float)
v_number(1)  # ok
v_number(1.0)  # ok
v_number("1")  # error
```
The package provides several pre-defined types validators:
```python
from decimal import Decimal
from datetime import date, datetime, time

from validation import (
    bool_validator, 
    int_validator, 
    float_validator, 
    decimal_validator, 
    str_validator, 
    date_validator, 
    datetime_validator, 
    time_validator, 
    tuple_validator, 
    list_validator, 
    set_validator, 
    dict_validator
)

bool_validator(True)  # ok
int_validator(1)  # ok
float_validator(1.0)  # ok
decimal_validator(Decimal("1.0"))  # ok
str_validator("1")  # ok
date_validator(date.today())  # ok
datetime_validator(datetime.now())  # ok
time_validator(time.min)  # ok
tuple_validator((True, 12, "hello"))  # ok
list_validator(["hello", "world"])  # ok
set_validator({"hello", "world"})  # ok
dict_validator({"hello": "world"})  # ok
```

### Development custom validators
The package provides a base class for creating custom validators: `BaseValidator`.
Need to inherit it and implement the following methods:
- `validate`. should return a boolean, is the value valid or not.
- `get_error_message`. should return a string which describes the reason of the validation failure.
- `get_inverted_error_message`. should return a string which describes the reason of the inverted validation failure.

```python
from validation import BaseValidator

class HelloWorldValidator(BaseValidator[str]):
    def validate(self, value: str) -> bool:
        lowered_value = value.lower()
        return "hello" in lowered_value and "world" in lowered_value

    def get_error_message(self, value: str) -> str:
        return "Value does not contain 'hello' and 'world' words"

    def get_inverted_error_message(self, value: str) -> str:
        return "Value contains 'hello' and 'world' words"

hw_validator = HelloWorldValidator()
hw_validator("Hello, the greatest World!")  # ok
hw_validator("Goodbye, world")  # error
```

### Validators combinations
The package also provides functionality for combining validators into one.
It's able to build different structures based on AND, OR and NOT clauses.
```python
v1 = Validator()
v2 = Validator()
v3 = Validator()

# combine via methods:
v = v1.clone()
v.conjoin(v2)
v.disjoin(v3.invert())
# on the same in logic operands notation:
v = v1 & v2 | ~v3
```
NB: use `clone` method for avoiding side effects of modifying original validators.

Several example:
```python
from validation import int_validator, float_validator, decimal_validator, none_validator
from validation import NumericValidator, TypesValidator

opt_number_validator = none_validator.clone()
opt_number_validator.disjoin(int_validator, float_validator, decimal_validator)
# none OR int OR float OR Decimal

opt_number_validator(None)  # ok
opt_number_validator(1)  # ok
opt_number_validator(3.14)  # ok

positive_number_validator = TypesValidator(int, float)
positive_number_validator &= NumericValidator(min_value=0, is_min_value_included=True)

positive_number_validator(1)  # ok
positive_number_validator(3.14)  # ok
positive_number_validator(-1)  # error
```
Also, it's able to join these validators with regular functions for building
 required validation flows. For example:
```python
from validation import StringLenValidator

def is_titled(value: str):
    assert value == value.title(), "Value is not titled"

titled_string_validator = StringLenValidator(20, min_len=1)
titled_string_validator.conjoin(is_titled)

titled_string_validator("Adam")  # ok
titled_string_validator("bob")  # error
```
NB: be careful with validators combinations!
It can be slower than a special validator based on direct checks in 10 times.
Need to make performance testing every combination of validators.

## For Developers

### Cloning the project

Run the following commands:
```bash
git clone https://github.com/ABKorotky/validation.git
cd validation
```

### Preparing a virtual environment

Run the following commands:
```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### Tox functionality
The package provides the following ['tox' tooling](https://tox.wiki/en/latest/):
- `cs`. Code Style. Checks project's code style using `black` and `flake8` tools.
- `ann`. Annotation. Checks the types annotations in the project using `mypy` tool.
- `utc`. Unit Tests with Coverage. Runs project unit tests and calculates the level of coverage.
- `format`. Formatting. Reformats code in the project using `black` and `isort` tools.
- `doc`. Documentation. Generates project's documentation using `sphinx` tool.
- `build`. Builds an archive for distributing the project via PyPI.
- `upload`. Uploads a prepared distribution archive into one of PyPI (main or test). Uses Test PyPI by default.

Run `tox l` command for details.

### Development rules and agreements
Follow Python's principles [PEP 20 – The Zen of Python](https://peps.python.org/pep-0020/):
- Simple is better than complex.
- Explicit is better than implicit. And so on...

Follow ["SOLID"](https://en.wikipedia.org/wiki/SOLID) principles:
- Single responsibility principle.
- Open–closed principle.
- Liskov substitution principle.
- Interface segregation principle.
- Dependency inversion principle.

### Branching model
Based on "GitHub-Flow". Extends by release branches on demand. Rules:
- `main` branch is default stable branch. It uses for releasing new stable distributions.
- Use different `<feature>` branches for developing. Count of commits in feature branches and them messages are not limited.
- Code in "feature" branches should be prepared and tested properly before merging. Running `tox` should pass successfully.
- Merging branches is enabled in the same branch from it was born. Squash commits before merging. Make rebasing on target branch, merge with `--ff-only` strategy.
- Merging code in `main` branch is an intention to release it. So, almost all commits in `main` branch should be tagged.
- Follow [PEP 440](https://peps.python.org/pep-0440/) principles for tagging commits.
- Tags in `<major>.<minor>.<patch>` in `main` branch are placeholders for creating corresponded release branches.
- Use release branches for maintaining several versions at the same time. Format of release branches is `release/<major>.<minor>`.
- Tags on `main` branch should increase monotonic. It's forbidden to create tags in sequence like: `0.2.0` -> `0.2.1` -> `0.3.0` -> `0.3.1` -> `0.2.2`. Start a release branch `release/0.2` from tag `0.2.1` and implement required logic. Mark the commit in the release branch as `0.2.2` and release it.
- Use `cherry-pick` mechanisms for transferring changes between `main` branch and supported release branches. So, make `cherry-pick` of `0.2.2` commit from `release/0.2` branch into `main` and deliver it as `0.3.2` for instance.

Recap: Every time commits structure in the project should look as a tree.

### Releasing new distributions flow
1. Create a `feature` branch from `main` or release one.
2. Make corresponding changes. Don't be afraid to run `tox -e format` and `tox` sometimes during development.
3. Run `tox -e doc`.
4. Examine generated documentation.
5. Squash all commits into one and rebase your changes on the actual state of the target branch.
6. Write what you have done in `CHANGELOG.md` file into the corresponding section. Don't forget to actualize the `VERSION` of these changes in `validation/__init__.py` file.
7. Examine diff before merging, clean it from accidentally committed garbage.
8. Run `tox -e format` on ready for merging commit.
9. Run `tox` of ready for merging commit. Ensure that the command passed successfully.
10. Merge your `feature` branch into target one: `main` or one of `release`.
11. Mark the commit by tag according to the version from `CHANGELOG.md` file.
12. Prepare a distribution from the tag. Run `tox -e build`. Make final checks with generated archive. Ensure it is installed properly.
13. Publish the archive in Test PyPI. Run `tox -e upload -- dist/validation-<version>.tar.gz`. Ensure that the distribution is installed properly from Test PyPI. Prepare a temporary environment and run `pip install --extra-index-url=https://test.pypi.org/simple/ validation`.
14. Publish the archive in main PyPI. Run `export PYPI_REPOSITORY_ALIAS=pypi` for switching uploading to main PyPI and repeat uploading via `tox -e upload -- ...`. Ensure that the distribution is installed properly from PyPI. Prepare a temporary environment and run `pip install validation`.

Use this flow for releasing distributions from release branches.
