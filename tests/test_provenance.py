"""Tests for machine-readable provenance and snapshot lineage."""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import provenance


class ProvenanceTests(unittest.TestCase):
    def test_committed_manifest_validates_end_to_end(self):
        provenance.validate()

    def test_generated_manifest_contains_all_lineage_records(self):
        manifest = provenance.generate("unit test validation")
        self.assertEqual(manifest["provenance_version"], "1.0.0")
        self.assertEqual(
            {item["dataset_id"] for item in manifest["datasets"]},
            {"iana-media-types", "iana-uri-schemes", "ecf-matrix", "resolver-paths"},
        )
        for item in manifest["datasets"]:
            self.assertEqual(len(item["dataset_sha256"]), 64)
            self.assertEqual(len(item["parser_sha256"]), 64)
            self.assertTrue(item["schema_id"].startswith("https://lists.technehub.com/schemas/v1.0.0/"))

    def test_manifest_rejects_dataset_digest_mismatch(self):
        manifest = provenance.generate("unit test validation")
        manifest["datasets"][0]["dataset_sha256"] = "0" * 64
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "provenance.json"
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "content digest mismatch"):
                provenance.validate(path)

    def test_manifest_rejects_parser_implementation_drift(self):
        manifest = provenance.generate("unit test validation")
        manifest["datasets"][0]["parser_sha256"] = "0" * 64
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "provenance.json"
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "parser implementation digest mismatch"):
                provenance.validate(path)

    def test_manifest_rejects_source_metadata_drift(self):
        manifest = provenance.generate("unit test validation")
        manifest["datasets"][0]["snapshot_date"] = "2000-01-01"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "provenance.json"
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "differs from snapshot metadata"):
                provenance.validate(path)


if __name__ == "__main__":
    unittest.main()
