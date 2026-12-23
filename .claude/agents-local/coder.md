Read the base rules first: `~/.claude/templates/python/agents-local/coder.md`; the rules below are of this project only and refine or override them.

- A public class is in the `__all__` of its module and in the import and
  the `__all__` of `validation/__init__.py`.
- Docs of a change: a fragment in `changelog.d/` (an empty
  `+<slug>.misc.md` for an internal change), the README for consumers
  when the API changes.
- Targets: `make format`, then `make check`. Coverage stays at or
  above 95%.
