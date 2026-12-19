# Contributing

[uv](https://docs.astral.sh/uv/) provides the environments and the
interpreters; everything goes through `make`:

```bash
git clone https://github.com/abkarotki/validation.git
cd validation
make            # the list of targets
make check      # what CI runs: lint, coverage, wheel-test, doc, cl-check
make format     # isort, black
make test       # the unit tests on the working tree (quick)
make wheel-test # the tests on the built wheel, Python 3.13, 3.14, 3.15
make perf       # the comparison with third-party libraries
```

Every change adds a news fragment to `changelog.d/` (see its README).

## Releasing

1. A pull request per change, squashed into `main`.
2. `make release VERSION=X.Y.Z` from `main`: the branch `release-X.Y.Z`, the
   version set, `CHANGELOG.md` collated from `changelog.d/`; its pull
   request merged.
3. `make tag VERSION=X.Y.Z`: the tag on the merge commit starts the workflow
   `release`, which tests the wheel, publishes it to TestPyPI, tests it from
   there and, after the approval of the environment `pypi`, publishes it to
   PyPI.

## Rules of the repository

- Follow [PEP 20](https://peps.python.org/pep-0020/) (simple is better than
  complex, explicit is better than implicit) and the
  [SOLID](https://en.wikipedia.org/wiki/SOLID) principles.
- A failed check raises `ValueError(code, owner, value, *details)` and builds
  no text; a report is built on demand by a visitor (see
  [explanation](explanation.md)). Keep the valid path and the failed path
  free of anything a report needs.
- A new validator is exported from `validation/__init__.py` (its `__all__`)
  and has tests in `tests/test_<module>.py`.
- Tests use stdlib `unittest`; coverage is at least 95%, `make coverage`
  fails below.
- Every pull request carries a fragment in `changelog.d/` (an empty
  `+<slug>.misc.md` for an internal change).
- The supported interpreters are listed in three places: `PYTHONS` in the
  `Makefile`, the classifiers of `pyproject.toml` and the `wheel` matrix of
  `.github/workflows/ci.yml`. Change them together.

## AI agents

The repository is worked with AI agents; their rules for this repository
are in [`.claude/agents-local/`](../.claude/agents-local/).
