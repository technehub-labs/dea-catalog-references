"""Attach source retrieval evidence to generated reference snapshots."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OBSERVATIONS = Path("/tmp/opendea-source-observations.json")

def snapshot_metadata(source_id: str, snapshot_path: Path) -> dict:
    existing = {}
    if snapshot_path.exists():
        try:
            existing = json.loads(snapshot_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            existing = {}
    metadata = {
        key: existing[key]
        for key in ("snapshot_date", "source_observed_at", "source_sha256", "source_etag", "source_last_modified")
        if key in existing
    }
    if OBSERVATIONS.exists():
        observations = json.loads(OBSERVATIONS.read_text(encoding="utf-8"))
        observed = observations.get("sources", {}).get(source_id)
        if observed:
            metadata.update({
                "snapshot_date": observed["retrieved_at"][:10],
                "source_observed_at": observed["retrieved_at"],
                "source_sha256": observed["sha256"],
                "source_etag": observed.get("etag"),
                "source_last_modified": observed.get("last_modified"),
            })
    return metadata
