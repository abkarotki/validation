# Validation Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

<!-- towncrier release notes start -->

## [0.8.0] - 2026-12-23
### Added
- Added `JsonReportBuilder`, a report builder that gives an error as plain dicts and lists ready for `json.dumps`, and `violation_schema()`, the JSON Schema (OpenAPI 3.1) of that report. `ReportBuilder` is now exported by `validation.contrib.reports`.

### Changed
- The report builder now walks the error. A validator's `accept(visitor, err)` calls one method of the visitor (`visit_leaf`, `visit_not`, `visit_any_of`, `visit_tuple`, `visit_collection`, `visit_map`, `visit_dict`, `visit_custom`), and the visitor decodes the error and recurses with `visit(err, source=None, value=UNKNOWN)`. Breaking: the package `validation.contrib.errors` was renamed `validation.contrib.reports`; `ErrorVisitor` moved to `validation.contrib.reports.interfaces` with the new methods and is no longer exported by `validation`; `explain_error`, `_accept_own` and `BaseValidator.explain` were removed (use `ViolationBuilder().visit(err)`); `members` of `AllOfValidator` and `AnyOfValidator` became a public read-only property. A custom structural validator is now reported by `ViolationBuilder` as a plain leaf, without the nested violation and the path of the inner error it gave before; a report builder that overrides `visit_custom` can build the nested report.

## [0.7.0] - 2026-12-19
### Added
- Added `validation.contrib.builders.from_dataclass`, which builds a validator of a dict from a dataclass, and `OptionalKey` for the keys a dict may lack.
- Typed the validators by the type of the value they accept (`BaseValidator[str]`, `ValidatorType[str]`), with `&` and `|` inferring the type both operands accept.

### Changed
- Made `DictValidator` fail a missing key by itself with the code `DICT_MISSING_KEY` instead of handing `None` to its validator.
- Moved `Violation` and `ViolationBuilder` from `validation.builders` to `validation.contrib.errors`.

## [0.6.0] - 2026-12-19
### Added
- Added `AllOfValidator`, `AnyOfValidator` and `NotValidator`, the nodes `&`, `|` and `~` build over shared operands, and made `&` and `|` work with a function on the left.

### Changed
- Changed the call of a validator without inversion or disjunction to run its chain directly: 23-32% less time on valid values and 39-55% on invalid ones in the perf stand, and validators pickled by 0.5.0 get the new flag recomputed on load.

### Fixed
- Fixed the precedence of `~` and `|` against `&`: `(~a) & b` inverts `a` alone and `(a | b) & c` checks `c` after either alternative.

### Removed
- Removed `conjoin`, `disjoin`, `invert`, `set_final`, `clone`, `&=` and `|=`, because validators are immutable now: combine with `&`, `|` and `~` (they never change their operands), pass the items of a long chain to `AllOfValidator(*items)`, and use `named()` for a copy with a rule name; validators pickled by 0.5.x no longer load.

## [0.5.0] - 2026-12-19
### Added
- Added `Violation` and `ViolationBuilder` in `validation.builders`, `ErrorVisitor`, `BaseValidator.explain`, `accept` and `describe` to build a report of an error on demand, `BaseValidator.name`, `BaseValidator.named` to set a rule name, and the class attributes `rule_name` and `ERR_CODE`.

### Changed
- Changed the form of the errors in `args`: `(code, owner, value, *details)`. The code replaces the text for every error (leaves, inversion, structures). A disjunction error carries an owner as the second item (`("ANY_OF", self, value, *errors)`), and a failed map key has a code of its own and now carries the key as the failing item, not the map value (pre-alpha, breaking).

## [0.4.0] - 2026-01-10
### Added
- Add `size_validator` parameter for `ListValidator` and `SetValidator`. See `validators/structural.py` file for details.
### Changed
- Refactor performance tests. See `performance_testing` directory for details.

## [0.3.1] - 2026-01-06
### Changed
- Refactor the current and prepare new performance tests. See `tests/test_performance_comparison.py` file for details.

## [0.3.0] - 2026-01-03
### Added
- Implement `structural` validators. See `validators/structural.py` file for details.
### Changed
- Refactor basic validation functionality. See `validation/base.py` and `validation/common.py` files for details.
### Removed
- Remove `StringLenValidator` from the project. Use `SizeValidator` instead.

## [0.2.0] - 2025-12-22
### Added
- Prepare tests for the functionality. See `tests/` directory for details.
- Implement `StringRegexValidator` for validate strings by regex. See `validation/common.py` file for details.
- Implement `StringLenValidator` for validate strings. See `validation/common.py` file for details.
- Implement `NumericValidator` for check numbers ranges. See `validation/common.py` file for details.
- Implement `ValuesSetValidator` for check that a tested value is in predefined set of values. See `validation/common.py` file for details.
- Implement `TypesValidator` for checking types of values. See `validation/common.py` file for details.
- Implement `NullValidator` for implement `Optional` functionality. See `validation/common.py` file for details.
- Implement validators basic functionality. See `validators/base.py` file for details.

## [0.1.0] - 2025-12-22

### Added
- Generate the skeleton of the project. See `./` directory for details.
