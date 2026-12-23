__all__ = (
    "JsonReportBuilder",
    "violation_schema",
)

import typing as t

from .builder import ReportBuilder, type_name

if t.TYPE_CHECKING:
    from validation.base import AnyOfValidator, BaseValidator, NotValidator

JsonReport = dict[str, t.Any]


def violation_schema(ref: str = "#/components/schemas/Violation") -> JsonReport:
    """The JSON Schema (OpenAPI 3.1) of a report of `JsonReportBuilder`.

    `ref` is where the caller puts the schema in its document: the
    alternatives of a failed `|` refer to it. Every call returns a new dict.
    """
    return {
        "type": "object",
        "required": ["code", "rule", "message", "path", "value_type"],
        "properties": {
            "code": {"type": "string"},
            "rule": {"type": "string"},
            "message": {"type": "string"},
            "path": {
                "type": "array",
                "items": {"type": ["string", "integer"]},
            },
            "value_type": {"type": "string"},
            "alternatives": {"type": "array", "items": {"$ref": ref}},
        },
    }


def _json_key(key: t.Hashable) -> t.Union[str, int]:
    if type(key) is str or type(key) is int:
        return t.cast("t.Union[str, int]", key)
    return str(key)


class JsonReportBuilder(ReportBuilder[JsonReport]):
    """Builds the report of an error as plain dicts and lists.

    The result goes through `json.dumps` as it is. The checked value is
    never stored: only the name of its type. `violation_schema()` describes
    the result. Use it as `JsonReportBuilder().visit(err)`.
    """

    def leaf(self, validator: "BaseValidator", err: ValueError) -> JsonReport:
        return {
            "code": err.args[0],
            "rule": validator.name,
            "message": validator.describe(err),
            "value_type": type_name(err.args[2]),
            "path": [],
        }

    def inverted(
        self, validator: "NotValidator", err: ValueError
    ) -> JsonReport:
        return {
            "code": err.args[0],
            "rule": f"not_{validator.name}",
            "message": "Inverted validator",
            "value_type": type_name(err.args[2]),
            "path": [],
        }

    def any_of(
        self,
        validator: "AnyOfValidator",
        err: ValueError,
        alternatives: list[JsonReport],
    ) -> JsonReport:
        return {
            "code": err.args[0],
            "rule": validator.own_name or "any_of",
            "message": "Value does not match any of the alternatives",
            "value_type": type_name(err.args[2]),
            "path": [],
            "alternatives": alternatives,
        }

    def item(self, key: t.Hashable, inner: JsonReport) -> JsonReport:
        inner["path"].insert(0, _json_key(key))
        return inner

    def map_key(self, key: t.Hashable, inner: JsonReport) -> JsonReport:
        inner["path"][:0] = [_json_key(key), "<key>"]
        return inner

    def foreign(
        self, source: t.Any, err: ValueError, value: t.Any
    ) -> JsonReport:
        name = getattr(source, "name", None)
        if not isinstance(name, str) or not name:
            name = getattr(source, "__name__", None)
        if not isinstance(name, str) or not name:
            name = "unknown"
        return {
            "code": "FOREIGN",
            "rule": name,
            "message": str(err.args[0]) if err.args else "",
            "value_type": type_name(value),
            "path": [],
        }
