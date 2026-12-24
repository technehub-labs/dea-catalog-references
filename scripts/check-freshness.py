#!/usr/bin/env python3
"""Observe upstream sources without changing published snapshots."""
from __future__ import annotations
import argparse, hashlib, json, os, sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
POLICY_PATH = ROOT / "config/freshness-policy.json"
BASELINE_PATH = ROOT / "data/freshness-baseline.json"

def utc_now():
    return datetime.now(timezone.utc)

def iso(dt):
    return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

def _fetch(url, headers, timeout):
    request = Request(url, headers={"User-Agent": "OpenDEA-Reference-Registry-Freshness/1.0", **headers})
    try:
        with urlopen(request, timeout=timeout) as response:
            return response.status, response.read(), dict(response.headers.items())
    except HTTPError as exc:
        if exc.code == 304:
            return 304, b"", dict(exc.headers.items())
        raise

def evaluate(source, baseline, now, fetcher=_fetch, timeout=30):
    headers = {}
    if baseline.get("etag"):
        headers["If-None-Match"] = baseline["etag"]
    if baseline.get("last_modified"):
        headers["If-Modified-Since"] = baseline["last_modified"]
    result = {
        "id": source["id"], "name": source["name"], "url": source["url"],
        "snapshot_path": source["snapshot_path"], "refresh_cadence_days": source["refresh_cadence_days"],
        "stale_after_days": source["stale_after_days"], "observed_at": iso(now),
        "http_status": None, "etag": None, "last_modified": None, "upstream_sha256": None,
        "baseline_sha256": baseline.get("sha256"), "change_status": None,
        "snapshot_date": None, "snapshot_age_days": None, "snapshot_source_sha256": None, "source_alignment_status": None, "freshness_status": None, "error": None
    }
    try:
        status, body, response_headers = fetcher(source["url"], headers, timeout)
        result["http_status"] = status
        result["etag"] = response_headers.get("ETag") or response_headers.get("etag") or baseline.get("etag")
        result["last_modified"] = response_headers.get("Last-Modified") or response_headers.get("last-modified") or baseline.get("last_modified")
        if status == 304:
            result["upstream_sha256"] = baseline.get("sha256")
            result["change_status"] = "unchanged" if baseline.get("sha256") else "baseline_missing"
        else:
            digest = hashlib.sha256(body).hexdigest()
            result["upstream_sha256"] = digest
            if not baseline.get("sha256"):
                result["change_status"] = "baseline_missing"
            elif digest == baseline["sha256"]:
                result["change_status"] = "unchanged"
            else:
                result["change_status"] = "changed"
    except Exception as exc:
        result["change_status"] = "fetch_failed"
        result["error"] = f"{type(exc).__name__}: {exc}"
    try:
        snapshot = json.loads((ROOT / source["snapshot_path"]).read_text(encoding="utf-8"))
        snapshot_date = snapshot.get("snapshot_date")
        if snapshot_date:
            snapshot_day = datetime.strptime(snapshot_date, "%Y-%m-%d").date()
            age = (now.date() - snapshot_day).days
            result["snapshot_date"] = snapshot_date
            result["snapshot_age_days"] = age
            if age > source["stale_after_days"]:
                result["freshness_status"] = "stale"
            elif age > source["refresh_cadence_days"]:
                result["freshness_status"] = "refresh_due"
            else:
                result["freshness_status"] = "within_threshold"
        else:
            result["freshness_status"] = "snapshot_date_missing"
        result["snapshot_source_sha256"] = snapshot.get("source_sha256")
        if result["upstream_sha256"] and result["snapshot_source_sha256"]:
            result["source_alignment_status"] = "aligned" if result["upstream_sha256"] == result["snapshot_source_sha256"] else "snapshot_outdated"
        else:
            result["source_alignment_status"] = "unknown"
    except Exception as exc:
        result["freshness_status"] = "snapshot_metadata_unavailable"
        result["error"] = (result["error"] + "; " if result["error"] else "") + f"{type(exc).__name__}: {exc}"
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="build/freshness-report.json")
    parser.add_argument("--accept-baseline", action="store_true",
        help="accept source digests only after corresponding snapshots have been reconciled and reviewed")
    args = parser.parse_args()
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    baseline_doc = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))
    now = utc_now()
    results = [evaluate(src, baseline_doc["sources"].get(src["id"], {}), now,
                        timeout=policy["request_timeout_seconds"]) for src in policy["sources"]]
    if args.accept_baseline:
        if any(r["change_status"] == "fetch_failed" or not r["upstream_sha256"] or r["snapshot_source_sha256"] != r["upstream_sha256"] for r in results):
            print("Baseline not accepted: one or more source observations failed.", file=sys.stderr)
            return 2
        for r in results:
            baseline_doc["sources"][r["id"]] = {
                "sha256": r["upstream_sha256"], "etag": r["etag"],
                "last_modified": r["last_modified"], "accepted_at": iso(now)
            }
        BASELINE_PATH.write_text(json.dumps(baseline_doc, indent=2) + "\n", encoding="utf-8")
    attention = [r for r in results if r["change_status"] in {"changed","baseline_missing","fetch_failed"}
                 or r["freshness_status"] != "within_threshold"
                 or r["source_alignment_status"] in {"snapshot_outdated", "unknown"}]
    report = {"report_version":"1.0.0","observed_at":iso(now),
              "overall_status":"review_required" if attention else "within_policy",
              "attention_count":len(attention),"policy_version":policy["policy_version"],"sources":results}
    output = ROOT / args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    summary = "; ".join(f'{r["id"]}: {r["change_status"]}/{r["freshness_status"]}/{r["source_alignment_status"]}' for r in results)
    print(f'Freshness status: {report["overall_status"]} ({len(attention)} item(s) require review)')
    print(summary)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as stream:
            stream.write(f'overall_status={report["overall_status"]}\n')
            stream.write(f'attention_count={len(attention)}\n')
            stream.write(f'summary={summary}\n')
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
