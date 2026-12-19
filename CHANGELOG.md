# Validation Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

<!-- towncrier release notes start -->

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
