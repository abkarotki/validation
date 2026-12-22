"""Sphinx configuration; ``make doc`` builds it."""

from importlib.metadata import version as _dist_version

project = "Validation"
author = "Aliaksandr Karotki"
copyright = f"2025, {author}"
release = _dist_version("ak-validation")
version = ".".join(release.split(".")[:2])

extensions: list[str] = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
]
templates_path: list[str] = []
exclude_patterns: list[str] = ["build", "Thumbs.db", ".DS_Store"]
autodoc_member_order = "bysource"

# The annotations that name BaseValidator are strings (the class is imported
# under TYPE_CHECKING), and it is documented twice: in `validation` and in
# `validation.base`. A fixed target keeps the cross-reference unambiguous.
autodoc_type_aliases: dict[str, str] = {
    "BaseValidator": "validation.base.BaseValidator",
    "NotValidator": "validation.base.NotValidator",
    "AnyOfValidator": "validation.base.AnyOfValidator",
}

html_theme = "alabaster"
