Read the base rules first: `~/.claude/templates/python/agents-local/tester.md`; the rules below are of this project only and refine or override them.

- Only `tests/` is yours; `performance_testing/` (comparison with
  third-party libraries, not part of the checks) is not.
- One test file a module: `validation/<module>.py` is
  `tests/test_<module>.py`; a module of `validation/contrib/<package>/` is
  `tests/contrib/<package>/test_<module>.py`.
- A validator reports failure by raising; the test checks the exception
  type and that a valid value passes with no exception.
- Combinators (`&`, `|`, `~` and the nodes `AllOfValidator`,
  `AnyOfValidator`, `NotValidator`) get a case each on a valid and an
  invalid value; validators are immutable, so a case also checks that the
  operands are unchanged after combining.
- Targets: `make test`; one module
  `uv run python -m unittest tests.test_<module>`.
