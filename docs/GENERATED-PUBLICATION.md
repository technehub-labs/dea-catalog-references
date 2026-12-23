# Generated publication output

The JSON mirrors, source XML snapshots and provenance, generator scripts, and
`data/paths.tsv` are the tracked source inputs. Per-record HTML and Path B-1
redirect shims are generated publication artifacts and are not committed.

## Build and publish

The Pages workflow runs `python3 scripts/build-html.py`, validates the
complete generated surface with `python3 scripts/validate-data.py`, then
assembles the repository and generated output into the Pages artifact.

The following directories are generated during CI and local builds:

- `media-types/application/`: IANA application media-type record pages.
- `dea/application/`: Path B-1 redirect shims for application media types.

The public URL paths do not change. The published pages remain available at
`/media-types/application/{subtype}` and `/dea/application/{subtype}`.
Only the Git storage layout changes.

## Integrity requirements

The validator checks the complete IANA record counts, uniqueness of canonical
identifiers, presence of every generated record page, Path B-1 shim coverage
and targets, personal-name redaction, and the SHA256SUMS manifest. CI generates
the HTML before running these assertions, so a clean checkout is sufficient.
