# Rules of validation for the tester

Adds to the agent `tester` of claude-kit (`~/.claude/agents/tester.md`),
which reads this file; how Python tests are written comes with the brief
(`~/.claude/standards/`).

- Only `tests/` is yours; `performance_testing/` (comparison with
  third-party libraries, not part of the checks) is not.
- A module of `validation/contrib/<package>/` is tested in
  `tests/contrib/<package>/test_<module>.py`.
- A validator reports failure by raising; the test checks the exception
  type and that a valid value passes with no exception.
- Combinators (`&`, `|`, `~` and the nodes `AllOfValidator`,
  `AnyOfValidator`, `NotValidator`) get a case each on a valid and an
  invalid value; validators are immutable, so a case also checks that the
  operands are unchanged after combining.
- Targets: `make test`; one module
  `uv run python -m unittest tests.test_<module>`.
