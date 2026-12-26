"""Validate published reference datasets against their versioned JSON Schemas."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
SCHEMAS = ROOT / "schemas"

DATASETS = (
    ("data/media-types/iana-media-types.json", "schemas/iana-media-types.schema.json", "records"),
    ("data/uri-schemes/iana-uri-schemes.json", "schemas/iana-uri-schemes.schema.json", "records"),
    ("data/ecf-coordinates/coordinates.json", "schemas/ecf-coordinates.schema.json", "coordinates"),
)


def load_schema(relative_path: str) -> dict:
    schema = json.loads((ROOT / relative_path).read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return schema


def validate_instance(instance: dict, schema: dict, label: str = "instance") -> None:
    validator = Draft202012Validator(schema)
    errors = sorted(
        validator.iter_errors(instance),
        key=lambda error: (list(map(str, error.absolute_path)), error.message),
    )
    if errors:
        details = "; ".join(
            f"{label} at /{'/'.join(map(str, error.absolute_path)) or '<root>'}: {error.message}"
            for error in errors[:8]
        )
        raise ValueError(details)


def _check_count_maps(
    document: dict,
    records: list[dict],
    fields: tuple[tuple[str, str], ...],
    label: str,
) -> None:
    for aggregate_field, record_field in fields:
        actual = dict(sorted(Counter(record[record_field] for record in records).items()))
        declared = document.get(aggregate_field, {})
        if actual != dict(sorted(declared.items())):
            raise ValueError(f"{label}: {aggregate_field} does not match record contents")


def _check_reference_counts(records: list[dict], label: str) -> None:
    for index, record in enumerate(records):
        refs = record.get("references", [])
        declared = record.get("references_count_by_type")
        if refs:
            actual = dict(sorted(Counter(ref["type"] for ref in refs).items()))
            if declared != actual:
                raise ValueError(
                    f"{label}: record {index} references_count_by_type does not match references"
                )
        elif declared:
            raise ValueError(f"{label}: record {index} has reference counts but no references")


def _validate_path_catalogue() -> int:
    schema = load_schema("schemas/resolver-path-row.schema.json")
    validator = Draft202012Validator(schema)
    path = ROOT / "data/paths.tsv"
    seen: set[str] = set()
    count = 0
    for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw:
            continue
        parts = raw.split("\t")
        if len(parts) != 2:
            raise ValueError(f"data/paths.tsv:{line_number}: expected exactly two tab-separated fields")
        row = {"path": parts[0], "target": parts[1]}
        errors = list(validator.iter_errors(row))
        if errors:
            raise ValueError(f"data/paths.tsv:{line_number}: {errors[0].message}")
        if row["path"] in seen:
            raise ValueError(f"data/paths.tsv:{line_number}: duplicate path {row['path']!r}")
        seen.add(row["path"])
        expected_target = (
            "/media-types/" + row["path"] if "/" in row["path"]
            else "/uri-schemes/" + row["path"]
        )
        if row["target"] != expected_target:
            raise ValueError(
                f"data/paths.tsv:{line_number}: target {row['target']!r} "
                f"does not correspond to path {row['path']!r}"
            )
        count += 1
    if count == 0:
        raise ValueError("data/paths.tsv is empty")
    return count


def validate_all() -> None:
    loaded: dict[str, dict] = {}
    for data_path, schema_path, collection in DATASETS:
        document = json.loads((ROOT / data_path).read_text(encoding="utf-8"))
        validate_instance(document, load_schema(schema_path), data_path)
        records = document[collection]
        if document["count"] != len(records):
            raise ValueError(f"{data_path}: count does not match {collection} length")
        loaded[data_path] = document
        print(f"OK   {data_path} conforms to {schema_path} ({len(records)} entries)")

    media = loaded["data/media-types/iana-media-types.json"]
    media_records = media["records"]
    _check_count_maps(
        media, media_records,
        (("per_type_counts", "type"), ("status_counts", "status")),
        "media types",
    )
    _check_reference_counts(media_records, "media types")
    for index, record in enumerate(media_records):
        if record["name"] != f'{record["type"]}/{record["subtype"]}':
            raise ValueError(f"media types: record {index} name is not its type/subtype pair")

    uri = loaded["data/uri-schemes/iana-uri-schemes.json"]
    uri_records = uri["records"]
    _check_count_maps(uri, uri_records, (("status_counts", "status"),), "URI schemes")
    _check_reference_counts(uri_records, "URI schemes")
    names = [record["name"].lower() for record in uri_records]
    if len(names) != len(set(names)):
        raise ValueError("URI schemes: duplicate case-insensitive scheme names")

    ecf = loaded["data/ecf-coordinates/coordinates.json"]
    expected_pairs = {(domain, stage) for domain in ecf["domains"] for stage in ecf["stages"]}
    actual_pairs = {(item["domain"], item["stage"]) for item in ecf["coordinates"]}
    if actual_pairs != expected_pairs:
        raise ValueError("ECF coordinates do not enumerate the declared domain/stage Cartesian product")
    if len(actual_pairs) != len(ecf["coordinates"]):
        raise ValueError("ECF coordinates contain duplicate domain/stage pairs")

    path_count = _validate_path_catalogue()
    print(f"OK   data/paths.tsv conforms to resolver row schema ({path_count} entries)")


if __name__ == "__main__":
    validate_all()
    print("All JSON Schema and cross-record contract checks passed.")
