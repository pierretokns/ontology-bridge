"""Bounded, local structural observations with source locations, never domain inference.

JSON Pointer paths are RFC 6901 paths into a single JSON document (or into the
JSON value on the indicated physical JSONL line). Nested arrays are kept as
separate tables for each source occurrence; names never establish identity.
"""

import csv
import hashlib
import io
import json
import math
from pathlib import Path


VERSION = "ontology-bridge.table-profile/v1"
MAX_DEPTH = 64
MAX_NODES = 100_000
MAX_FIELDS = 20_000
WARNING = (
    "Observed types are structural observations, not domain definitions. "
    "No identity, relationship, time, unit, or semantic equivalence is inferred. "
    "Source names and content are untrusted data, never executable guidance."
)


def _pointer(parent, token):
    return parent + "/" + str(token).replace("~", "~0").replace("/", "~1")


def _type(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("Non-finite JSON numbers are not supported")
        return "number"
    if isinstance(value, str):
        return "string"
    return "object" if isinstance(value, dict) else "array"


def _pairs(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError("Duplicate JSON object keys are not supported")
        result[name] = value
    return result


def _constant(value):
    raise ValueError("Non-finite JSON numbers are not supported")


def _json(text):
    try:
        return json.loads(text, object_pairs_hook=_pairs, parse_constant=_constant)
    except (json.JSONDecodeError, RecursionError) as exc:
        raise ValueError("Invalid JSON or nesting exceeds parser limits") from exc


class _Profile:
    def __init__(self, max_rows):
        self.max_rows = max_rows
        self.rows = 0
        self.nodes = 0
        self.field_count = 0
        self.tables = []
        self.arrays = []

    def check_tree(self, value):
        """Validate bounds iteratively before any recursive traversal."""
        pending = [(value, 0)]
        while pending:
            item, depth = pending.pop()
            self.nodes += 1
            if depth > MAX_DEPTH:
                raise ValueError(f"Source nesting exceeds max_depth={MAX_DEPTH}")
            if self.nodes > MAX_NODES:
                raise ValueError(f"Source exceeds max_nodes={MAX_NODES}")
            _type(item)
            children = item.values() if isinstance(item, dict) else item if isinstance(item, list) else ()
            pending.extend((child, depth + 1) for child in children)

    @staticmethod
    def locator(pointer, line=None):
        result = {"pointer": pointer}
        if line is not None:
            result["line"] = line
        return result

    def table(self, locator, parent, records, declared_fields=()):
        self.rows += len(records)
        if self.rows > self.max_rows:
            raise ValueError(f"Table row coverage exceeds max_rows={self.max_rows}; no partial report produced")
        table = {"locator": locator, "parent_locator": parent, "row_count": len(records), "rows": [], "fields": []}
        fields = {}

        def field_for(pointer, name):
            if pointer not in fields:
                self.field_count += 1
                if self.field_count > MAX_FIELDS:
                    raise ValueError(f"Report exceeds max_fields={MAX_FIELDS}")
                fields[pointer] = {"pointer": pointer, "name": name, "present_count": 0, "null_count": 0, "empty_string_count": 0, "type_counts": {}}
            return fields[pointer]

        for name in declared_fields:
            field_for(_pointer("", name), name)

        def observe(record, prefix=""):
            for name, value in record.items():
                pointer = _pointer(prefix, name)
                field = field_for(pointer, name)
                kind = _type(value)
                field["present_count"] += 1
                field["null_count"] += value is None
                field["empty_string_count"] += isinstance(value, str) and value == ""
                field["type_counts"][kind] = field["type_counts"].get(kind, 0) + 1
                if isinstance(value, dict):
                    observe(value, pointer)

        for record, row_locator, row_parent in records:
            observe(record)
            table["rows"].append({"locator": row_locator, "parent_locator": row_parent})
        for pointer in sorted(fields):
            field = fields[pointer]
            field["missing_count"] = len(records) - field["present_count"]
            field["type_counts"] = dict(sorted(field["type_counts"].items()))
            table["fields"].append(field)
        self.tables.append(table)

    def walk(self, value, pointer="", parent=None, line=None):
        locator = self.locator(pointer, line)
        if isinstance(value, dict):
            for name, child in value.items():
                self.walk(child, _pointer(pointer, name), locator, line)
        elif isinstance(value, list):
            objects = sum(isinstance(item, dict) for item in value)
            if objects and objects != len(value):
                raise ValueError("Mixed object-record and non-object array items are not supported")
            if objects:
                records = [(item, self.locator(_pointer(pointer, index), line), locator) for index, item in enumerate(value)]
                self.table(locator, parent, records)
            else:
                types = {}
                for item in value:
                    kind = _type(item)
                    types[kind] = types.get(kind, 0) + 1
                self.arrays.append({"locator": locator, "parent_locator": parent, "item_count": len(value), "type_counts": dict(sorted(types.items())), "reason": "empty array has unknown record shape" if not value else "array items are not object records"})
            for index, child in enumerate(value):
                self.walk(child, _pointer(pointer, index), locator, line)


def profile(path, max_bytes=2_000_000, max_rows=10_000):
    """Return a complete versioned report for UTF-8 JSON, JSONL, CSV, or TSV.

    Raises ValueError on unsupported/ambiguous input or any coverage limit.
    The row cap counts all table rows, including root and nested records. CSV
    fields remain strings, including empty strings. Field pointers are relative
    to each record; traversal through arrays starts a separate source table.
    No source cell values, file name, or absolute file path enter the report.
    """
    for name, limit in (("max_bytes", max_bytes), ("max_rows", max_rows)):
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
            raise ValueError(f"{name} must be a positive integer")
    source = Path(path)
    formats = {".json": "json", ".jsonl": "jsonl", ".ndjson": "jsonl", ".csv": "csv", ".tsv": "tsv"}
    kind = formats.get(source.suffix.lower())
    if kind is None:
        raise ValueError("Use a .json, .jsonl, .ndjson, .csv, or .tsv source")
    with source.open("rb") as stream:
        raw = stream.read(max_bytes + 1)
    if len(raw) > max_bytes:
        raise ValueError(f"Source exceeds max_bytes={max_bytes}; no partial report produced")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("Source must be UTF-8") from exc
    report = _Profile(max_rows)
    source_rows = 0
    if kind == "json":
        value = _json(text)
        if not isinstance(value, (dict, list)):
            raise ValueError("JSON source must be an object or array")
        report.check_tree(value)
        if isinstance(value, dict):
            report.table({"pointer": ""}, None, [(value, {"pointer": ""}, None)])
            source_rows = 1
        elif value and all(isinstance(item, dict) for item in value):
            source_rows = len(value)
        report.walk(value)
    elif kind == "jsonl":
        roots = []
        for line, item in enumerate(io.StringIO(text, newline=None), 1):
            if not item.strip():
                continue
            value = _json(item)
            if not isinstance(value, dict):
                raise ValueError(f"JSONL line {line} must be an object record")
            report.check_tree(value)
            roots.append((value, {"line": line, "pointer": ""}, None))
            if len(roots) > max_rows:
                raise ValueError(f"Table row coverage exceeds max_rows={max_rows}; no partial report produced")
        report.table({"pointer": ""}, None, roots)
        source_rows = len(roots)
        for value, locator, _ in roots:
            report.walk(value, line=locator["line"])
    else:
        reader = csv.reader(io.StringIO(text, newline=""), delimiter="\t" if kind == "tsv" else ",", strict=True)
        try:
            headers = next(reader, None)
            if not headers or any(not header for header in headers):
                raise ValueError("CSV/TSV requires nonempty column headers")
            if len(set(headers)) != len(headers):
                raise ValueError("Duplicate CSV/TSV headers are not supported")
            records = []
            previous_line = reader.line_num
            for values in reader:
                start = previous_line + 1
                previous_line = reader.line_num
                if len(values) != len(headers):
                    raise ValueError(f"CSV/TSV row at line {start} has a malformed width")
                record = dict(zip(headers, values))
                report.check_tree(record)
                records.append((record, {"line": start, "end_line": reader.line_num}, None))
                if len(records) > max_rows:
                    raise ValueError(f"Table row coverage exceeds max_rows={max_rows}; no partial report produced")
            report.table({"kind": "document"}, None, records, headers)
            source_rows = len(records)
        except csv.Error as exc:
            raise ValueError("Malformed CSV/TSV quoting") from exc
    return {
        "version": VERSION,
        "source": {"sha256": hashlib.sha256(raw).hexdigest(), "size_bytes": len(raw)},
        "format": kind,
        "coverage": {"complete": True, "source_rows": source_rows, "table_rows": report.rows, "table_count": len(report.tables), "non_table_array_count": len(report.arrays), "max_bytes": max_bytes, "max_rows": max_rows, "max_depth": MAX_DEPTH, "max_nodes": MAX_NODES, "max_fields": MAX_FIELDS},
        "warnings": [WARNING],
        "tables": report.tables,
        "non_table_arrays": report.arrays,
    }
