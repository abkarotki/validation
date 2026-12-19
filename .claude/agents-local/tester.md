# Rules of validation for the tester

Besides the rules of the Python libraries of the kit, below, the rules
of this repository:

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

Rules of the kit for Python libraries:

- Stdlib `unittest`, no pytest, no framework of fixtures. A test that
  awaits is a method of an `IsolatedAsyncioTestCase`; the rest may be a
  `TestCase`.
- Checks are methods, `self.assertEqual`, `self.assertTrue`,
  `self.assertRaises` (as a context manager) and the others, never a bare
  `assert`: it vanishes under `python -O` and says less when it fails. This
  holds for the tests written on `unittest`.
- The same check over several inputs: `with self.subTest(...)` in a loop,
  not a copy of the test.
- A mock (`unittest.mock`) only at the edge of the system (network, disk,
  clock), patched where the code under test looks it up; never the object
  under test or its neighbours.
- Time, randomness and order are fixed or injected, or the test asserts what
  holds for every outcome; a test that passes by luck is a red in waiting.
- The tests run on the built wheel outside the repository root: import the
  package by name, read no file by a path from the repository, and let a
  data file the test needs sit in `tests/`.
- Tests are annotated enough for the type checker of the project; no
  `# type: ignore` to silence it without the reason beside it.
- One test file a module: `<package>/<module>.py` is
  `tests/test_<module>.py` (`tests/contrib/<package>/` for contrib); the name of a test tells the behaviour.
- Type parameters are named after what fills them (`ResultType`,
  `EntityType`, `**ConstructorParams`), never `T`, `T1`, `R`, `V`, `P`.
