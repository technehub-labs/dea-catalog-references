# Upstream freshness and governed refresh

## Purpose

The registry consumes three upstream sources: the IANA media-type registry, the IANA URI-scheme registry and the ECF matrix maintained by dea-metaframework. Freshness monitoring makes source changes, snapshot age and source-to-snapshot alignment observable without granting the scheduled workflow authority to rewrite published data.

## Policy

config/freshness-policy.json is the policy source. It defines the source URL, local snapshot, expected refresh cadence and staleness threshold.

| Source | Expected review cadence | Stale threshold |
|---|---:|---:|
| IANA media types | 7 days | 45 days |
| IANA URI schemes | 7 days | 45 days |
| ECF matrix | 30 days | 90 days |

Cadence means a refresh review is due. The stale threshold marks the snapshot as beyond the allowed age. These are operational policy values and may be changed only through review.

## Observation and comparison

The scheduled workflow runs weekly. scripts/check-freshness.py:

1. Requests each configured source, using ETag and Last-Modified conditional headers when accepted baseline validators are available.
2. Records the UTC observation time, HTTP result, returned validators and SHA-256 digest of the observed source body.
3. Reads the snapshot date and source digest from the local JSON mirror.
4. Compares the live source digest with the accepted baseline and with the digest from which the current snapshot was generated.
5. Reports unchanged, changed, baseline_missing or fetch_failed, together with within_threshold, refresh_due, stale or metadata-unavailable freshness status.
6. Publishes the machine-readable report at /data/freshness.json and retains the workflow artifact for 90 days.

A missing ETag or Last-Modified value is not a failure. The content digest remains the comparison mechanism. A 304 response is treated as unchanged only when a previously accepted digest exists.

## Snapshot provenance

When a maintainer runs scripts/build.sh --fetch, scripts/fetch-iana.sh captures the retrieved source body hashes, retrieval timestamp and available HTTP validators in a temporary observation file. The parsers copy that evidence into the generated dataset metadata:

- snapshot_date
- source_observed_at
- source_sha256
- source_etag
- source_last_modified

An offline build does not stamp the current date onto old cached source files. It preserves the existing snapshot metadata. scripts/build.sh also removes any stale temporary observation file before an offline build.

## Change control

The freshness workflow has read-only repository content permissions. It does not update tracked JSON, checksums, parser outputs or the baseline. If a source changes, the snapshot is stale, the baseline has not been accepted or a fetch fails, it opens one deduplicated review issue and publishes the report.

The preferred execution path is the GitHub Actions workflow `.github/workflows/governed-source-refresh.yml`, manually dispatched from `main` through **Actions → Governed source refresh → Run workflow**. It runs in a hosted runner and retains a 90-day evidence artifact, including fetched source inputs, observations, generated snapshots and execution metadata.

The workflow performs these operations in order:

1. Fetch the authoritative IANA XML registries and ECF matrix, and capture source retrieval evidence.
2. Regenerate the JSON snapshots, publication HTML and checksum manifest.
3. Run the unit tests, registry invariant validator and patch-hygiene check.
4. Observe the refreshed snapshots against the live upstream sources.
5. Optionally accept the source baseline only when the maintainer explicitly selects the `accept_baseline` dispatch input and all snapshot digests match the live source bodies.
6. If all required steps pass, create or update a pull request containing the generated changes. The workflow does not push directly to `main`.

For the initial unbaselined refresh, dispatch with `accept_baseline=false`. Review and merge the snapshot refresh PR first. Then dispatch the workflow again with `accept_baseline=true`; the workflow refetches and rebuilds the sources, verifies exact digest alignment, and proposes a separate baseline PR. If upstream record counts or other invariants have changed, validation fails and no refresh PR is created. The 90-day artifact preserves the fetched source inputs and generated evidence so the discrepancy can be reviewed. Update invariant expectations only through a separately reviewed implementation change after examining the upstream differences.

The `--accept-baseline` operation refuses to accept a source digest unless the corresponding generated snapshot records the exact same source digest. This prevents accepting an upstream change while leaving the published snapshot behind. The scheduled freshness observer remains read-only and does not invoke this workflow.

## Failure interpretation

| Condition | Meaning | Required response |
|---|---|---|
| unchanged | Source digest matches accepted baseline | No source-content change detected |
| changed | Source digest differs from accepted baseline | Reconcile source and snapshot through a PR |
| baseline_missing | No accepted source digest exists | Establish baseline only after snapshot reconciliation |
| fetch_failed | Source could not be observed | Investigate availability; do not infer that data is unchanged |
| refresh_due | Snapshot age exceeds its review cadence | Review whether refresh is required |
| stale | Snapshot age exceeds its maximum threshold | Prioritise a governed refresh |
| snapshot_outdated | Snapshot source digest differs from observed source | Regenerate and review the snapshot |

The public report is an observation record, not a claim that every upstream source is continuously available. A failed observation remains distinguishable from an unchanged source.
