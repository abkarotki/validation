# Reference

Every public validator of `validation` and `validation.presets`: its
constructor, what it checks and the error it raises. The API reference
generated from the code is built by `make doc` into `docs/build/` (open
`docs/build/index.html`).

## Common rules

- A validator is called with a value: `validator(value)`. It returns `None`
  for a valid value and raises `ValueError` for an invalid one; the first
  failure stops the check.
- Every error is `ValueError(code, owner, value, *details)`: `code` is the
  `ERR_CODE` of the validator class, `owner` the validator that raised it,
  `value` the checked value, `details` the parameters of the check (listed
  below). A validator of a structure puts the failed item, its key or index
  and the inner error there: `(code, owner, item, key_or_index, inner_error)`.
- A validator never changes after it is built. `a & b`, `a | b` and `~a`
  return a new `AllOfValidator`, `AnyOfValidator` or `NotValidator` that
  holds its operands (shared, not copied); an unnamed node of the same kind
  is spread into its members, so `a & b & c` is one node of three. A
  function may stand on the left: `is_titled & a`. For a long chain pass
  every item to the constructor: `AllOfValidator(*items)`.
- A plain callable that raises `ValueError` is accepted wherever a validator
  is, but it has no `accept()` or name.
- Everything below is importable from `validation`, except the presets
  (`validation.presets`), the report builders (`validation.contrib.reports`) and
  `TITLE`, `AUTHOR`, `VERSION` and the other module constants.

## The type parameter

A validator is generic in the type of the value it can be called with:
`BaseValidator[str]` accepts a `str`. `ValidatorType[str]` is
`Callable[[str], None]`; a bare `ValidatorType` means `Callable[[Any], None]`
(under `mypy --strict`, with `disallow_any_generics`, write `ValidatorType[t.Any]`
and `BaseValidator[t.Any]` instead).
The parameter is contravariant: a validator of `Any` or `Sized` fits where a
validator of `str` is expected. It describes the input, not a result: a
validator returns nothing. Only the annotations carry it; nothing changes at
run time. See [what the type parameter means](explanation.md).

## Validators of values

### `NoneValidator()`

- Valid: `None`. Code `NONE`, no details. Accepts `Any`.

### `TypesValidator(*types)`

- Valid: an instance of one of `types` (`isinstance`). Code `TYPE`, details:
  the tuple of the types. Accepts `Any`.

### `ValuesSetValidator(*values)`

- Valid: a value equal to one of `values` (`in`). Code `VALUES`, details:
  the tuple of the values. `ValuesSetValidator[ValueType]` accepts the
  type of its values.

### `NumericValidator(min=None, is_min_included=False, max=None, is_max_included=False)`

- Valid: a number within the range; a bound is excluded unless its
  `is_*_included` is true. A bound that is `None` is not checked.
- `AssertionError` when both bounds are `None` or `min > max`.
- Code `RANGE`, details: `min`, `is_min_included`, `max`, `is_max_included`.
- It does not check the type: `"x"` raises the `TypeError` of the comparison.
- `NumericValidator[NumericType]` accepts the type of its bounds.

### `SizeValidator(size)`

- Valid: a value with `len(value) == size`. Code `SIZE`, details: the size.
  Accepts `Sized`.

### `SizeRangeValidator(max, min=0)`

- Valid: a value with `min <= len(value) <= max`. Note the order: the
  maximum comes first. Code `SIZE_RANGE`, details: `min`, `max`.
- `AssertionError` for a negative bound or `min > max`.
- Accepts `Sized`.

### `StringRegexValidator(pattern)`

- Valid: a string that `re.match` matches with `pattern`: the match is
  anchored at the start only, so end the pattern with `$` to check the whole
  string. Code `REGEX`, details: the pattern. Accepts `str`.

## Validators of structures

All of them accept `Any`: they check the type of the value themselves.

Each one checks the type first, then the size when it takes one, then the
items.

### `TupleValidator(*validators)`

- Valid: a `tuple` of exactly `len(validators)` items; the item at a position
  is checked by the validator at the same position.
- Codes: `TYPE`, `SIZE`, `TUPLE_ITEM`.

### `ListValidator(item_validator, size_validator=None)`

- Valid: a `list` whose every item passes `item_validator`, and whose size
  passes `size_validator` if it is given.
- Codes: `TYPE`, those of the size validator, `COLLECTION_ITEM`.

### `SetValidator(item_validator, size_validator=None)`

- The same for a `set`.

### `MapValidator(key_validator, value_validator, size_validator=None)`

- Valid: a `dict` whose every key passes `key_validator` and every value
  passes `value_validator`, and whose size passes `size_validator` if it is
  given.
- Codes: `TYPE`, those of the size validator, `MAP_KEY` (details: the key,
  the inner error; the item is the key), `MAP_VALUE`.

### `DictValidator(**validators)`

- Valid: a `dict` that holds every name and whose value for each passes its
  validator. A missing name fails with `DICT_MISSING_KEY`, whatever its
  validator accepts; an explicit `None` is checked by the validator. Names
  the validator does not list are not checked.
- Codes: `TYPE`, `DICT_ITEM` (details: the inner error), `DICT_MISSING_KEY`
  (the item is the whole dict; a report gives the path of the key).
- `OptionalKey(validator)` as the validator of a name marks the key as
  optional: a dict that lacks it passes, a dict that holds it (`None`
  included) is checked by `validator`. `items_validators` holds the inner
  validator, `optional_keys` (a `frozenset` of names) the optional names.

### `OptionalKey(validator)`

An immutable wrapper, accepted by `DictValidator` and `DictValueValidator`
as the value of a name. It is not a validator itself.

## Contrib builders

### `validation.contrib.builders.from_dataclass(cls)`

Returns a `DictValidator` for a raw dict shaped like the dataclass `cls`. It
checks the dict and builds no object. A field with `default` or
`default_factory` becomes an `OptionalKey`; a field with `init=False` is
skipped, as are `ClassVar` and `InitVar` pseudo-fields (they are not in
`dataclasses.fields`). A field a dict lacks and that has no default fails with
`DICT_MISSING_KEY`. A type that is not in the table, `frozenset` included, and a
dataclass that refers to itself raise `TypeError` when the validator is
built, naming the field.

| type of a field | validator |
|-----------------|-----------|
| `bool`, `int`, `float`, `str`, `Decimal`, `date`, `time`, `datetime` | the preset `<name>_type_validator` (a literal `isinstance`) |
| `None` | `none_validator` |
| `X \| Y`, `Optional[X]` | `AnyOfValidator` of the derived validators |
| `Literal[a, b]` | `ValuesSetValidator(a, b)` |
| `list[X]`, `set[X]` | `ListValidator`, `SetValidator` |
| `dict[K, V]` | `MapValidator` |
| `tuple[X, ...]` | a `tuple` check, then every item by `X` |
| `tuple[X, Y]` | `TupleValidator` |
| bare `list`, `dict`, `set`, `tuple` (`typing.List` and the like without arguments too) | the preset type check |
| `Any` | accepts any value; the key is still required unless it has a default |
| a dataclass | `from_dataclass` of it, recursively |
| `Annotated[X, v, ...]` | the validator of `X`, then every callable `v` in order; other metadata is ignored |

## Presets

`validation.presets` holds ready-made validators (use `&` or `|` to extend
one; they never change):

| name | valid |
|------|-------|
| `none_validator` | `None` |
| `bool_type_validator` | `bool` |
| `int_type_validator` | `int` (a `bool` is an `int` too) |
| `float_type_validator` | `float` |
| `decimal_type_validator` | `decimal.Decimal` |
| `str_type_validator` | `str` |
| `date_type_validator` | `datetime.date` |
| `time_type_validator` | `datetime.time` |
| `datetime_type_validator` | `datetime.datetime` |
| `tuple_type_validator` | `tuple` |
| `list_type_validator` | `list` |
| `set_type_validator` | `set` |
| `dict_type_validator` | `dict` |
| `opt_<name>_type_validator` | the same type, or `None`, for each of the types above except `none` |

## Bases and the report

### `BaseValueValidator[ValueType]`

- The base of a validator of one check: implement `validate(value)`, with
  the value annotated as `ValueType`. See
  [write a custom validator](how-to/custom-validators.md).

### `BaseValidator`

- Members:
  - `ERR_CODE` and `rule_name`: the code and the rule name of the class;
  - `named(name)`: a copy with its own rule name; `name`: the rule name of
    the violations of the validator itself, `own_name`: the name set by
    `named()` or `None`;
  - `accept(visitor, err)`: calls the method of the visitor for the kind of
    this validator (`visit_leaf` by default); the visitor builds the report;
  - `describe(err)`: the text of an error of the own check;
  - the operators `&`, `|`, `~`; `&` and `|` give a validator of the
    type both operands accept.
- The codes `INVERTED` (`~`) and `ANY_OF` (`|`) are reserved. The error of
  `|` is `("ANY_OF", owner, value, *errors)`: the errors of the alternatives in
  the order they are written; `owner` is the `AnyOfValidator`. The error of
  `~` is `("INVERTED", owner, value)`; `owner` is the `NotValidator`. A
  subclass of `BaseValueValidator` cannot take these codes.

### `AllOfValidator[ValueType](*members)`

- `members`: the members, a read-only tuple.
- Valid: a value that passes every member, checked in order. It has no code
  of its own: the error of a member goes up as it is.

### `AnyOfValidator[ValueType](*members)`

- `members`: the members, a read-only tuple.
- Valid: a value that passes any member; the first one that passes ends the
  check. Code `ANY_OF`, details: the error of every member.

### `NotValidator[ValueType](member)`

- Valid: a value the member rejects with a `ValueError`. Code `INVERTED`, no
  details.

### `validation.contrib.reports.interfaces.ErrorVisitor[ResultType]`

- The interface of a report builder, closed: validators accept only it. It
  is not exported by `validation`. `visit(err, source=None, value=UNKNOWN)`
  is the entry point and the recursion: it finds the validator in the error
  and returns `validator.accept(self, err)`; an error of another shape goes
  to `visit_foreign(source, err, value)`, where `source` is the nearest
  validator or function that ran and `value` the checked value (`UNKNOWN`
  when it is not known).
- The methods `visit_leaf`, `visit_not`, `visit_any_of`, `visit_tuple`,
  `visit_collection`, `visit_map`, `visit_dict` and `visit_foreign` raise
  `NotImplementedError` until overridden; each gets `(validator, err)`
  (`visit_foreign` gets `(source, err, value)`). `visit_custom` is for a
  custom structural validator and falls back to `visit_leaf`. A report
  builder decodes the error and reads the children through the public
  attributes of the validator it gets:
  - `visit_leaf`, `visit_custom`: a `BaseValidator`;
  - `visit_not`: a `NotValidator`;
  - `visit_any_of`: an `AnyOfValidator`, read `members` (the errors of the
    alternatives are `err.args[3:]`, in the same order);
  - `visit_tuple`: a `TupleValueValidator`, read `items_validators`;
  - `visit_collection`: a `CollectionItemsValidator`, read `validator`
    (not `item_validator`, that is the argument of `ListValidator`);
  - `visit_map`: a `MapItemsValidator`, read `key_validator` and
    `value_validator`;
  - `visit_dict`: a `DictValueValidator`, read `items_validators`.

  See [report errors](how-to/report-errors.md).

### `validation.contrib.reports.ViolationBuilder` and `Violation`

- `ViolationBuilder()` is an `ErrorVisitor[Violation]`; use
  `ViolationBuilder().visit(err)`. A `Violation` has the
  fields `code`, `rule`, `message`, `path`, `value_type` and `alternatives`.
  A failed key of a map ends the path with `"<key>"`.
- An error of another shape gives the code `"FOREIGN"`; the rule is the
  `name` of the source, or the `__name__` of a function, or `"unknown"`.

### `validation.contrib.reports.ReportBuilder[ResultType]`

- An `ErrorVisitor` that walks the error for a subclass: it decodes every
  kind of failure, recurses into the failed items and alternatives, and
  calls one hook for what it found. A subclass implements the hooks only:
  - `leaf(validator, err)`: the own check of a validator failed;
  - `inverted(validator, err)`: an inverted validator passed;
  - `any_of(validator, err, alternatives)`: all the alternatives failed;
    `alternatives` holds their reports in the order of the members;
  - `item(key, inner)`: an item of a tuple, a collection, a dict or a map
    failed; `inner` is the report of the item;
  - `map_key(key, inner)`: the key of an item of a map failed;
  - `foreign(source, err, value)`: an error of another shape.
- A hook that is not overridden raises `NotImplementedError`.

### `validation.contrib.reports.JsonReportBuilder` and `violation_schema`

- `JsonReportBuilder()` is a `ReportBuilder[dict]`; use
  `JsonReportBuilder().visit(err)`. It gives the data of a `Violation` as
  plain dicts and lists that go through `json.dumps`: the keys `code`,
  `rule`, `message`, `value_type` (strings), `path` (a list, empty for a
  top-level failure) and, for a failed `|` only, `alternatives` (a list of
  reports of the same shape, in the order of the members). The checked value
  is never kept. A key of the path that is not exactly a `str` or an `int`
  (a `bool`, an enum member, a tuple) becomes `str(key)`.
- `violation_schema(ref="#/components/schemas/Violation")` returns a new
  JSON Schema (OpenAPI 3.1) dict of that report; `ref` is where the caller
  puts the schema, the alternatives refer to it. See
  [report errors](how-to/report-errors.md).
