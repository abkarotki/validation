# Rules of validation for the coder

Adds to the agent `coder` of claude-kit (`~/.claude/agents/coder.md`),
which reads this file; how Python is written comes with the brief
(`~/.claude/standards/`).

- A public class is also in the import and the `__all__` of
  `validation/__init__.py`.
- Docs of a change: the README for consumers when the API changes.
- Targets: `make format`, then `make check`. Coverage stays at or
  above 95%.
