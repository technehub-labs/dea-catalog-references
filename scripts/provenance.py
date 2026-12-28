"""Generate and validate machine-readable snapshot provenance and lineage."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "schemas/reference-provenance.schema.json"
MANIFEST_PATH = ROOT / "data/provenance.json"

DATASETS = (
    {
        "dataset_id": "iana-media-types",
        "path": "data/media-types/iana-media-types.json",
        "source_id": "iana-media-types",
        "source_url": "https://www.iana.org/assignments/media-types/media-types.xml",
        "source_reference": "IANA Media Types registry; RFC 6838",
        "parser_path": "scripts/parse-iana.py",
        "schema_path": "schemas/iana-media-types.schema.json",
        "policies": ["iana-xml-to-json:v1", "person-xref-redaction:v1"],
        "metadata_source": True,
    },
    {
        "dataset_id": "iana-uri-schemes",
        "path": "data/uri-schemes/iana-uri-schemes.json",
        "source_id": "iana-uri-schemes",
        "source_url": "https://www.iana.org/assignments/uri-schemes/uri-schemes.xml",
        "source_reference": "IANA URI Schemes sub-registry uri-schemes-1; RFC 3986 and RFC 7595",
        "parser_path": "scripts/parse-iana.py",
        "schema_path": "schemas/iana-uri-schemes.schema.json",
        "policies": ["iana-xml-to-json:v1", "person-xref-redaction:v1"],
        "metadata_source": True,
    },
    {
        "dataset_id": "ecf-matrix",
        "path": "data/ecf-coordinates/coordinates.json",
        "source_id": "ecf-matrix",
        "source_url": "https://raw.githubusercontent.com/technehub-labs/dea-metaframework/main/framework/matrix.md",
        "source_reference": "technehub-labs/dea-metaframework:framework/matrix.md; ECF 7 x 7 coordinate matrix",
        "parser_path": "scripts/parse-ecf.py",
        "schema_path": "schemas/ecf-coordinates.schema.json",
        "policies": ["ecf-markdown-matrix-extraction:v1"],
        "metadata_source": True,
    },
    {
        "dataset_id": "resolver-paths",
        "path": "data/paths.tsv",
        "source_id": "derived-resolver-paths",
        "source_url": "https://github.com/technehub-labs/dea-catalog-references/blob/main/data/paths.tsv",
        "source_reference": "Derived from the canonical IANA media-type and URI-scheme snapshots",
        "parser_path": "scripts/_paths.py",
        "schema_path": "schemas/resolver-path-row.schema.json",
        "policies": ["canonical-path-projection:v1"],
        "metadata_source": False,
    },
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_value(*args: str) -> str:
    try:
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        return "0" * 40


def schema_id(relative_path: str) -> str:
    schema = json.loads((ROOT / relative_path).read_text(encoding="utf-8"))
    return schema["$id"]


def generate(validation_reference: str, run_url: str | None = None) -> dict:
    datasets = []
    for spec in DATASETS:
        dataset_path = ROOT / spec["path"]
        raw = dataset_path.read_bytes()
        metadata = json.loads(raw) if spec["metadata_source"] else {}
        parser_path = ROOT / spec["parser_path"]
        datasets.append({
            "dataset_id": spec["dataset_id"],
            "path": spec["path"],
            "source_id": spec["source_id"],
            "source_url": spec["source_url"],
            "source_reference": spec["source_reference"],
            "source_retrieved_at": metadata.get("source_observed_at"),
            "source_etag": metadata.get("source_etag"),
            "source_last_modified": metadata.get("source_last_modified"),
            "snapshot_date": metadata.get("snapshot_date"),
            "source_sha256": metadata.get("source_sha256"),
            "dataset_sha256": hashlib.sha256(raw).hexdigest(),
            "schema_id": schema_id(spec["schema_path"]),
            "parser_path": spec["parser_path"],
            "parser_sha256": sha256(parser_path),
            "transformation_policies": spec["policies"],
        })

    sums = ROOT / "data/SHA256SUMS"
    workflow = os.environ.get("GITHUB_WORKFLOW", "local")
    run_id = os.environ.get("GITHUB_RUN_ID")
    run_attempt = os.environ.get("GITHUB_RUN_ATTEMPT")
    result = {
        "provenance_version": "1.0.0",
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "build": {
            "repository": "technehub-labs/dea-catalog-references",
            "commit": git_value("rev-parse", "HEAD"),
            "workflow": workflow,
            "run_id": run_id,
            "run_attempt": run_attempt,
        },
        "validation": {
            "status": "passed",
            "reference": validation_reference,
            **({"run_url": run_url} if run_url else {}),
        },
        "integrity_manifest": {
            "path": "data/SHA256SUMS",
            "sha256": sha256(sums),
        },
        "datasets": datasets,
    }
    return result


def validate(manifest_path: Path = MANIFEST_PATH) -> None:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    document = json.loads(manifest_path.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(document), key=lambda e: (list(map(str, e.absolute_path)), e.message))
    if errors:
        raise ValueError("; ".join(f"/{'/'.join(map(str, e.absolute_path))}: {e.message}" for e in errors[:8]))

    sums = ROOT / document["integrity_manifest"]["path"]
    if sha256(sums) != document["integrity_manifest"]["sha256"]:
        raise ValueError("data/SHA256SUMS digest does not match provenance manifest")
    entries = {entry["dataset_id"]: entry for entry in document["datasets"]}
    if len(entries) != len(DATASETS):
        raise ValueError("provenance manifest contains duplicate dataset identifiers")

    for spec in DATASETS:
        entry = entries.get(spec["dataset_id"])
        if entry is None:
            raise ValueError(f"provenance manifest is missing {spec['dataset_id']}")
        dataset_path = ROOT / spec["path"]
        if entry["path"] != spec["path"] or sha256(dataset_path) != entry["dataset_sha256"]:
            raise ValueError(f"{spec['dataset_id']}: dataset path or content digest mismatch")
        if entry["schema_id"] != schema_id(spec["schema_path"]):
            raise ValueError(f"{spec['dataset_id']}: schema identifier mismatch")
        if entry["parser_path"] != spec["parser_path"] or sha256(ROOT / spec["parser_path"]) != entry["parser_sha256"]:
            raise ValueError(f"{spec['dataset_id']}: parser implementation digest mismatch")
        if spec["metadata_source"]:
            source = json.loads(dataset_path.read_text(encoding="utf-8"))
            for manifest_key, source_key in (
                ("snapshot_date", "snapshot_date"),
                ("source_retrieved_at", "source_observed_at"),
                ("source_sha256", "source_sha256"),
                ("source_etag", "source_etag"),
                ("source_last_modified", "source_last_modified"),
            ):
                if entry[manifest_key] != source.get(source_key):
                    raise ValueError(f"{spec['dataset_id']}: {manifest_key} differs from snapshot metadata")
    print(f"OK   provenance manifest validates ({len(entries)} datasets; content, parser, schema and checksum lineage verified)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generate", action="store_true", help="generate data/provenance.json")
    parser.add_argument("--validation-reference", default="local validation")
    parser.add_argument("--run-url", default=os.environ.get("GITHUB_SERVER_URL", "") + "/" + os.environ.get("GITHUB_REPOSITORY", "") + "/actions/runs/" + os.environ.get("GITHUB_RUN_ID", "") if os.environ.get("GITHUB_RUN_ID") else None)
    args = parser.parse_args()
    if args.generate:
        MANIFEST_PATH.write_text(json.dumps(generate(args.validation_reference, args.run_url), indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {MANIFEST_PATH.relative_to(ROOT)}")
    validate()


if __name__ == "__main__":
    main()
