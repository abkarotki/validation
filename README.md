# Validation

Provides data validation functionality.
The package allows:
- Use pre-defined validators.
- Implement custom validators.
- Combine different validators into one.
- Work with third-party validators.

So, it's able to validate a wide range of data types or structures.
Also, the solution is fast enough. See the "Performance" section for details.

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

v1 = NumericValidator(min=1, max=10)  # (1, 10)
v2 = NumericValidator(
    min=20, 
    is_min_included=True, 
    max=30, 
    is_max_included=True
)  # [20m 30]
v3 = NumericValidator(min=0, is_min_included=True)  # [0, ∞)
v4 = NumericValidator(max=0)  # (-∞, 0)

v1(5)  # ok
v1(1)  # error
v1(10) # error

v2(20)  # ok
v2(30)  # ok
```

Checking strings:
```python
from validation import SizeRangeValidator, StringRegexValidator

v1 = SizeRangeValidator(15, min=1)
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

from validation.presets import (
    bool_type_validator, 
    int_type_validator, 
    float_type_validator, 
    decimal_type_validator, 
    str_type_validator, 
    date_type_validator, 
    datetime_type_validator, 
    time_type_validator, 
    tuple_type_validator, 
    list_type_validator, 
    set_type_validator, 
    dict_type_validator
)

bool_type_validator(True)  # ok
int_type_validator(1)  # ok
float_type_validator(1.0)  # ok
decimal_type_validator(Decimal("1.0"))  # ok
str_type_validator("1")  # ok
date_type_validator(date.today())  # ok
datetime_type_validator(datetime.now())  # ok
time_type_validator(time.min)  # ok
tuple_type_validator((True, 12, "hello"))  # ok
list_type_validator(["hello", "world"])  # ok
set_type_validator({"hello", "world"})  # ok
dict_type_validator({"hello": "world"})  # ok
```
Also, presets contain validators for optional-typed values. All of them have the same name with `opt_` prefix. For example:
```python
from validation.presets import (
    none_validator, 
    opt_bool_type_validator
)

none_validator(None)  # ok
none_validator(1)  # error

opt_bool_type_validator(None)  # ok
opt_bool_type_validator(True)  # ok
opt_bool_type_validator(1)  # error
```
Opt-validators are disjunction of typed-validators with the `none_validator`.

NB: All validators from presets are immutable! USe `clone()` method for getting copies of them for extending or combining with other validators.

### Structural validators
The library also provides basic validators for checking different structural objects: tuples, lists of something, sets of something, dicts with different structure and so on.
Several examples:
```python
from validation import TupleValidator, ListValidator, SetValidator, MapValidator, DictValidator, SizeRangeValidator, NumericValidator, StringRegexValidator
import validation.presets as vp

tuple_validator = TupleValidator(vp.bool_type_validator, vp.int_type_validator, vp.str_type_validator)
tuple_validator((True, 12, "hello"))  # ok
tuple_validator((True, "13", 12.0))  # error. incorrect one of items type
tuple_validator((True, 42))  # error. incorrect size
tuple_validator("not-a-tuple")  # error. not a tuple

integers_list_validator = ListValidator(item_validator=vp.int_type_validator)  # list of integers of any size
integers_list_validator([])  # ok
integers_list_validator([1, 2])  # ok
integers_list_validator(["hello"])  # error. incorrect item type

sized_integers_list_validator = integers_list_validator.clone() & SizeRangeValidator(min=3, max=5)
sized_integers_list_validator([1, 2, 3, 4])  # ok
sized_integers_list_validator([1, 2])  # error. invalid size

sized_hungred_integers_list_validator = sized_integers_list_validator.clone()
sized_hungred_integers_list_validator.item_validator &= NumericValidator(min=0, is_min_included=True, max=100, is_max_included=True)

sized_hungred_integers_list_validator([1, 2, 3])  # ok
sized_hungred_integers_list_validator([-5, 10, 50, 123])  # error. invalid items

# something similar is able for `SetValidator` instances.

map_validator = MapValidator(key_validator=vp.str_type_validator, value_validator=vp.float_type_validator)
map_validator({"zero": 0.0, "pi": 3.14, "exp": 2.71})  # ok
map_validator({"zero": 0})  # error. invalid some item's value
map_validator({0: 0.0})  # error. invalid some item's key

_name_surname_validator = StringRegexValidator(r'^[A-Z][a-z]+$')
person_data_validator = DictValidator(
    name=vp.str_type_validator.clone() & _name_surname_validator,
    surname=vp.str_type_validator.clone() & _name_surname_validator,
    age=vp.int_type_validator.clone() & NumericValidator(min=0, max=100),
)
person_data_validator({"name": "John", "surname": "Smith", "age": 18})  # ok
person_data_validator({"name": "John", "surname": "Smith", "age": 18, "sex": "male"})  # ok. the system checks only fields from validator's definition.
person_data_validator({"name": "John", "surname": "Smith"})  # error. age is missing
person_data_validator({"name": "John", "surname": "smith", "age": 18})  # error. invalid surname
```
And so on...

### Development custom validators
The package provides a base class for creating custom validators: `BaseValueValidator`.
Need to inherit it and implement the `validate` method. The method should raise `ValueError` if the value is invalid.
For example:
```python
from validation import BaseValueValidator

class HelloWorldValidator(BaseValueValidator):
    _words = ("hello", "world")

    def validate(self, value: str):
        lowered_value = value.lower()
        for w in self._words:
            if w not in lowered_value:
                raise ValueError(
                    "Value does not contain required words", self, value, self._words
                )

hw_validator = HelloWorldValidator()
hw_validator("Hello, the greatest World!")  # ok
hw_validator("Goodbye, world")  # error
```
NB: The library is basic. It doesn't provide any predefined error classes.
It just uses `ValueError` for validation failures. 
So, it will be a good idea to raise `ValueError` exceptions in yours custom validators with the following data:
```
raise ValueError(
    "<message>",
    <validator>,
    <invalid_value>,
    *<additional_data>,...
)
```
Following the rule allows parsing these validation errors in the generic way in the future.

### Validators combinations
The package also provides functionality for combining validators into one.
It's able to build different structures based on `AND`, `OR` and `NOT` clauses.
So, it's able to combine already prepared validators using Python's logical operators.
Also, there are several explicit methods for doing that:
- `conjoin(*args: "ValidatorType")` for `AND` clause.
- `disjoin(*args: "ValidatorType")` for `OR` clause.
- `invert()` for `NOT` clause.

NB: be careful! These methods modify original validators! Use the `clone()` method for avoiding mentioned side effects of modifying original validators.

For instance, we have five any validators. We can combine them in the following ways:
```python
v1 = ValidatorOne()
v2 = ValidatorTwo()
v3 = ValidatorThree()
v4 = ValidatorFour()
v5 = ValidatorFive()

# combine via methods:
v = v1.clone()
v.conjoin(v2, v3.invert())
v.disjoin(v4, v5.invert())
# on the same in logic operands notation:
v = (v1 & v2 & ~v3) | v4 | ~v5
```

Several real examples:
```python
from validation.presets import (
    int_type_validator, 
    float_type_validator, 
    decimal_type_validator, 
    none_validator,
)
from validation import NumericValidator, TypesValidator

opt_number_validator = none_validator.clone()
opt_number_validator.disjoin(
    int_type_validator, float_type_validator, decimal_type_validator
)
# none OR int OR float OR Decimal

opt_number_validator(None)  # ok
opt_number_validator(1)  # ok
opt_number_validator(3.14)  # ok

positive_number_validator = TypesValidator(int, float)
positive_number_validator &= NumericValidator(min=0, is_min_included=True)

positive_number_validator(1)  # ok
positive_number_validator(3.14)  # ok
positive_number_validator(-1)  # error
```
Also, it's able to join these validators with regular functions for building
 required validation flows. For example:
```python
from validation import SizeRangeValidator

def is_titled(value: str):
    assert value == value.title(), "Value is not titled"

titled_string_validator = SizeRangeValidator(20, min=1)
titled_string_validator.conjoin(is_titled)

titled_string_validator("Adam")  # ok
titled_string_validator("bob")  # error
```
NB: De careful with validators combinations!
It can be slower than a special validator based on direct checks in several times.
Need to make performance testing every combination of validators.

NB #2: These validators do NOT accumulate ALL errors! they stop validation and raise the first error happened.

#### Applying validators
Validators are applied in the following order:
1. The system runs ALL conjoined validators. In the same order as they were added.
2. If the step is completed successfully, the system ignores disjoined validators.
3. Otherwize a `ValidationError` happens, the system will try to apply disjoined validators. In the same order as they were added. If no registered disjoined validators, the system will raise this caught error.
4. During running disjoined validators, the system will accumulate all `ValidationError` from all failed checks. It stops on the first successful validation.
5. In case ALL disjoined validators failed, the system will raise the `ValidationError` wrapper with all accumulated errors.

Internally, every validator is the following structure:
```python
[
    [<own_validate_method>, *<extra conjoined validators>],
    *<extra disjunction chains>,
]
```

#### Best practices
- Analyze your data variation. Combine validators in the same order as they are expected to be used. It speeds up the validation process.
- Add lightweight validators before heavy ones. For example, you have to validate lists of dicts. If these lists should be some size, use `SizeRangeValidator(min, max)` before `ListValidator(item_validator=DictValidator(**validators))`.

## Performance
The performance of the library is compared with the following tools:
- [pydantic](https://docs.pydantic.dev/latest/)
- [jsonschema](https://python-jsonschema.readthedocs.io/en/stable/)
- [fastjsonschema](https://horejsek.github.io/python-fastjsonschema/)
- [marshmallow](https://marshmallow.readthedocs.io/en/latest/)
- [voluptuous](https://github.com/alecthomas/voluptuous)
- [cerberus](https://docs.python-cerberus.org/)


### Check "is a number, int or float"
Results:

|        scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|----------------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
|            valid int |         0.519 |       1.000 |      2.807 |    3.826 |     14.295 |          1.642 |  311.935 |     102.126 |      3.655 |
|          valid float |         0.558 |       1.000 |      2.730 |    4.174 |     13.331 |          1.493 |  272.959 |      89.666 |     10.057 |
|         invalid type |         0.288 |       1.000 |      2.940 |    3.874 |     14.578 |          3.226 |  168.496 |      54.690 |      8.013 |

### Check "is a titled string with a defined length"
Results:

|        scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|----------------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
|         valid string |         0.246 |       1.000 |      3.582 |    3.740 |     11.285 |          1.407 |  160.305 |      44.834 |      3.300 |
|         invalid type |         0.290 |       1.000 |      3.140 |    3.570 |     14.971 |          3.444 |  203.182 |      53.610 |      6.462 |
|       invalid length |         0.255 |       1.000 |      4.458 |    3.105 |     13.784 |          3.132 |  175.661 |      54.365 |      7.015 |
|        invalid regex |         0.190 |       1.000 |      3.960 |    2.397 |     11.786 |          2.718 |  128.163 |      37.192 |      5.689 |


### Check a "list of dicts with the personal data"
Results:

|        scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|----------------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
|  valid list of dicts |         0.059 |       1.000 |      6.460 |    2.402 |     30.735 |          2.099 |  123.987 |      39.512 |      9.330 |
|         invalid type |         0.287 |       1.000 |      4.641 |    5.858 |     15.125 |          4.428 |  280.253 |      52.497 |      6.520 |
|       invalid length |         0.241 |       1.000 |      5.387 |    8.320 |     82.664 |          4.737 |  428.483 |     128.677 |      8.140 |
|    invalid last item |         0.059 |       1.000 |      7.758 |    2.405 |     27.682 |          3.777 |  138.110 |      39.130 |     10.101 |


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
- `perf`. "Runs performance comparison tests, prints a text report".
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

### Running performance tests
Install required dependencies:
```bash
pip install -r requirements-performance.txt
```
Run `tox -e perf` command.
Analyze results.
