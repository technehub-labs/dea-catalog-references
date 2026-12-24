import hashlib
import importlib.util
import sys
import unittest
import json
import tempfile
from unittest.mock import patch
from datetime import datetime, timezone
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "check-freshness.py"
SPEC = importlib.util.spec_from_file_location("check_freshness", SCRIPT_PATH)
check_freshness = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_freshness)
evaluate = check_freshness.evaluate

class FreshnessEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.source = {"id":"fixture","name":"Fixture","url":"https://example.test/data",
            "snapshot_path":"data/media-types/iana-media-types.json","refresh_cadence_days":7,"stale_after_days":45}
        self.now = datetime(2026, 12, 24, tzinfo=timezone.utc)

    def fetcher(self, status=200, body=b"upstream", headers=None):
        return lambda *args: (status, body, headers or {})

    def test_changed_digest(self):
        result = evaluate(self.source, {"sha256":"a"*64,"etag":'"v1"'}, self.now,
                          self.fetcher(headers={"ETag":'"v2"'}))
        self.assertEqual(result["change_status"], "changed")

    def test_unchanged_digest_without_http_validators(self):
        digest = hashlib.sha256(b"upstream").hexdigest()
        result = evaluate(self.source, {"sha256":digest}, self.now, self.fetcher())
        self.assertEqual(result["change_status"], "unchanged")
        self.assertIsNone(result["etag"])
        self.assertIsNone(result["last_modified"])

    def test_not_modified_uses_accepted_digest(self):
        digest = hashlib.sha256(b"upstream").hexdigest()
        result = evaluate(self.source, {"sha256":digest,"etag":'"v1"'}, self.now,
                          self.fetcher(status=304, body=b"", headers={"ETag":'"v1"'}))
        self.assertEqual(result["change_status"], "unchanged")
        self.assertEqual(result["upstream_sha256"], digest)

    def test_missing_baseline(self):
        result = evaluate(self.source, {}, self.now, self.fetcher())
        self.assertEqual(result["change_status"], "baseline_missing")

    def test_fetch_failure(self):
        def fail(*args):
            raise TimeoutError("timed out")
        result = evaluate(self.source, {"sha256":"a"*64}, self.now, fail)
        self.assertEqual(result["change_status"], "fetch_failed")
        self.assertIn("timed out", result["error"])

    def test_snapshot_outdated_against_observed_source(self):
        digest = hashlib.sha256(b"upstream").hexdigest()
        with tempfile.TemporaryDirectory() as tmp:
            snapshot = Path(tmp) / self.source["snapshot_path"]
            snapshot.parent.mkdir(parents=True)
            snapshot.write_text(json.dumps({"snapshot_date":"2026-12-01","source_sha256":"b"*64}))
            with patch.object(check_freshness, "ROOT", Path(tmp)):
                result = evaluate(self.source, {"sha256":digest}, self.now, self.fetcher())
        self.assertEqual(result["source_alignment_status"], "snapshot_outdated")

    def test_stale_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            snapshot = Path(tmp) / self.source["snapshot_path"]
            snapshot.parent.mkdir(parents=True)
            snapshot.write_text(json.dumps({"snapshot_date": "2026-10-01"}))
            with patch.object(check_freshness, "ROOT", Path(tmp)):
                result = evaluate(self.source, {}, self.now, self.fetcher())
        self.assertEqual(result["freshness_status"], "stale")
        self.assertGreater(result["snapshot_age_days"], 45)

if __name__ == "__main__":
    unittest.main()
