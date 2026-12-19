# Rules of validation for the servicer

- One area, the root.
- A release publishes to TestPyPI on the tag, then to PyPI after the
  approval of the environment `pypi` on GitHub: the user's.
- The version is in `pyproject.toml` alone (`make release` sets it);
  `validation.VERSION` reads it from the distribution.
