#!/usr/bin/env python3
"""Capture hashes and HTTP validators for source files just fetched by fetch-iana.sh."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

SOURCES = {
    "iana-media-types": Path("/tmp/iana-media-types.xml"),
    "iana-uri-schemes": Path("/tmp/iana-uri-schemes.xml"),
    "ecf-matrix": Path("/tmp/ecf-matrix.md"),
}

def headers_for(path: Path) -> dict:
    header_path = Path(str(path) + ".headers")
    if not header_path.exists():
        return {}
    raw = header_path.read_text(encoding="iso-8859-1")
    blocks = [b for b in raw.replace("\r\n", "\n").split("\n\n") if b.startswith("HTTP/")]
    if not blocks:
        return {}
    result = {}
    for line in blocks[-1].splitlines()[1:]:
        if ":" in line:
            key, value = line.split(":", 1)
            result[key.strip().lower()] = value.strip()
    return result

def main():
    result = {"retrieved_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z"), "sources": {}}
    for source_id, path in SOURCES.items():
        body = path.read_bytes()
        headers = headers_for(path)
        result["sources"][source_id] = {
            "sha256": hashlib.sha256(body).hexdigest(),
            "etag": headers.get("etag"),
            "last_modified": headers.get("last-modified"),
        }
        result["sources"][source_id]["retrieved_at"] = result["retrieved_at"]
    Path("/tmp/opendea-source-observations.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("Captured source hashes, retrieval time and available HTTP validators.")

if __name__ == "__main__":
    main()
