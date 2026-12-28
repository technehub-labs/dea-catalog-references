"""Regression tests for the versioned reference-data schemas."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import schema_validation


class ReferenceSchemaTests(unittest.TestCase):
    def test_all_tracked_datasets_conform(self):
        schema_validation.validate_all()

    def test_schemas_are_valid_versioned_draft_2020_12_documents(self):
        schema_paths = [item[1] for item in schema_validation.DATASETS]
        schema_paths.extend(["schemas/resolver-path-row.schema.json", "schemas/reference-provenance.schema.json"])
        for schema_path in schema_paths:
            schema = schema_validation.load_schema(schema_path)
            self.assertIn("/schemas/v1.0.0/", schema["$id"])
            self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")

    def test_media_type_schema_rejects_missing_canonical_name(self):
        schema = schema_validation.load_schema("schemas/iana-media-types.schema.json")
        fixture = {
            "registry": "media-types",
            "type": "application",
            "subtype": "json",
            "status": "registered"
        }
        with self.assertRaises(ValueError):
            schema_validation.validate_instance(fixture, schema, "media-type fixture")

    def test_uri_scheme_schema_rejects_invalid_scheme_syntax(self):
        schema = schema_validation.load_schema("schemas/iana-uri-schemes.schema.json")
        fixture = {"registry": "uri-schemes", "name": "1https", "status": "Permanent", "type": "uri-scheme"}
        with self.assertRaises(ValueError):
            schema_validation.validate_instance(fixture, schema, "URI-scheme fixture")

    def test_ecf_schema_rejects_malformed_coordinate_identifier(self):
        schema = schema_validation.load_schema("schemas/ecf-coordinates.schema.json")
        fixture = {"id": "ecf:bad id.conceive", "domain": "Governance", "stage": "Conceive",
                   "domain_token": "governance", "stage_token": "conceive", "typical_work": "",
                   "matrix_url": "https://github.com/technehub-labs/dea-metaframework/blob/main/framework/matrix.md"}
        with self.assertRaises(ValueError):
            schema_validation.validate_instance(fixture, schema, "ECF coordinate fixture")

    def test_resolver_schema_rejects_unmapped_target(self):
        schema = schema_validation.load_schema("schemas/resolver-path-row.schema.json")
        fixture = {"path": "application/json", "target": "/uri-schemes/application/json"}
        with self.assertRaises(ValueError):
            schema_validation.validate_instance(fixture, schema, "resolver fixture")


if __name__ == "__main__":
    unittest.main()
