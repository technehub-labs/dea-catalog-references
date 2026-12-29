# Data provenance

## Machine-readable lineage

The current, machine-readable lineage record is [`data/provenance.json`](../data/provenance.json). It is the authoritative location for dynamic snapshot facts; this document explains their meaning and the controls applied to them.

The manifest is versioned independently from the dataset snapshots and their JSON Schema contracts. For each published dataset it records:

- authoritative source identifier, URL and registry/source reference;
- source retrieval timestamp, ETag and Last-Modified validator when supplied;
- snapshot date and upstream source-body SHA-256;
- published dataset content SHA-256;
- schema contract identifier and parser implementation path/digest;
- transformation and redaction policy identifiers;
- repository build commit and workflow/run context;
- validation status and a reference to the validating workflow result.

It covers the two IANA mirrors, the ECF coordinate projection and the derived resolver path catalogue. The resolver catalogue is explicitly marked as derived from the canonical IANA snapshots rather than misrepresented as an independent upstream registry.

`data/SHA256SUMS` remains the integrity manifest for the source JSON snapshots and resolver TSV. The provenance manifest records and verifies its digest and the individual dataset digests. It is intentionally not included in its own checksum manifest, avoiding a self-referential hash. Validation also recomputes parser digests and confirms that source metadata agrees with the source snapshots.

Generate the manifest after the data and schema gates have passed:

```bash
python3 scripts/provenance.py --generate --validation-reference "local build validation"
python3 scripts/provenance.py
```

The governed refresh workflow generates the manifest only after the refreshed snapshots pass validation, and records its workflow run URL. Routine validation, Pages publication and freshness publication verify the committed manifest before publication. A changed source, parser, schema identifier or dataset digest therefore requires an explicit lineage update in the same reviewed change.


Every mirror in this repo traces back to an authoritative external source. This document records the source URL, the standard reference, the snapshot date, and the **canonical record schema** for each mirror.

## IANA media types (`data/media-types/iana-media-types.json`)

- **Source URL**: <https://www.iana.org/assignments/media-types/media-types.xml>
- **Standard**: RFC 6838 (Media Type Specifications and Registration Procedures)
- **Snapshot date and retrieval time**: see the dataset metadata and `data/provenance.json`.
- **Record count**: read the current `count` property; the manifest records the exact snapshot digest.
- **Per-top-level-type counts**: read `per_type_counts` in the dataset JSON; do not duplicate dynamic counts in this document.
- **Status counts**: read `status_counts` in the dataset JSON.
- **Reproducible via**: `scripts/fetch-iana.sh` (re-fetch) + `scripts/parse-iana.py` (re-parse). The build is deterministic; only the snapshot date changes per fetch.
- **Audit hash**: see `data/SHA256SUMS` row 1

### Record schema (per `records[]` entry)

| field          | type   | description |
|----------------|--------|-------------|
| `registry`     | string | Always `"media-types"`. Lets downstream consumers distinguish from the URI-schemes registry without conflating the `type` semantics. |
| `name`         | string | Canonical RFC 6838 form: `{type}/{subtype}` (e.g. `application/json`). |
| `type`         | string | IANA top-level type (`application`, `audio`, `font`, `haptics`, `image`, `message`, `model`, `multipart`, `text`, `video`). |
| `subtype`      | string | Clean subtype suffix. IANA's ` - DEPRECATED ...` / ` (OBSOLETED ...)` annotation is stripped into a separate `annotation` field; the clean subtype is what appears in the per-record URL. |
| `status`       | string | One of `registered` / `deprecated` / `obsoleted` / `obsolete`. Derived from the IANA annotation when present, else `registered`. |
| `annotation`   | string? | IANA's raw annotation text (e.g. `OBSOLETED in favor of text/javascript`). Present only when `status != "registered"`. |
| `superseded_by`| string? | Canonical replacement when the annotation says `in favor of X`. Sometimes IANA writes the replacement without the leading `type/`; consumers should resolve against the source record's top-level type when not canonical. 17 records carry this field. |
| `template`     | string? | The template content-type string from `<file type="template">`. Used in `Content-Type` headers when a subtype is a structured family with multiple variants; populated for **all 2,366** records that IANA lists with a template file. |
| `references`   | array? | List of `{type, data}` pairs extracted from `<xref>` elements (rfc / person / draft / uri / registry). |

### Notable schema corrections in Slice 1

The pre-Slice-1 mirror conflated the subtype suffix with the canonical media type (stored as `name = "json"` for `application/json`) and silently dropped 61 records whose subtype crossed multiple top-level types (the IANA `*/*example` placeholder exists under eight top-level types). The current schema fixes this; the count goes from 2,305 to 2,366.

The pre-Slice-1 mirror also truncated 2 media-type names where IANA's `<name>` element nested an `<xref>` (e.g. `vnd.geo+json (OBSOLETED by rfc7946 in favor of application/geo+json)`); xref expansion now recovers the full text.

### Personal-data hygiene (applied at parse time)

Every `<xref type="person">` `data` value in this mirror is replaced with a deterministic opaque token of the form `redacted:person:<6-char-prefix-of-sha256-of(data+salt)>`, where the salt is the constant string `openDEA-catalog-refs-v1` (documented in `scripts/parse-iana.py` and `docs/LICENSING-AND-LIA.md`). Same input name => same token; the `references_count_by_type` aggregate stat on every record preserves the structural signal (the count and distribution of registrant contacts) without naming anyone. The validator (`scripts/validate-data.py::validate_person_xref_redaction`) makes this a regression-grade invariant: any record whose `references[].type = "person"` carries a `data` value other than the redaction token format blocks the CI gate with rc=1.

Why this is done is documented in the long-form `docs/LICENSING-AND-LIA.md`; the short-form human surface is `licensing.html`. The exposed surface area after redaction: 2,016 + 344 = 2,360 redaction tokens across both mirrors; zero raw personal names remain in the JSON mirror files as of the 2026-10-20 rebuild.

## IANA URI schemes (`data/uri-schemes/iana-uri-schemes.json`)

- **Source URL**: <https://www.iana.org/assignments/uri-schemes/uri-schemes.xml>
- **Sub-registry**: `uri-schemes-1` ("Uniform Resource Identifier (URI) Schemes"). The XML also contains three sibling sub-registries under `ipn-scheme-uri-*` (Ipn Scheme URI Allocator Identifiers, Default Allocator Node Numbers, Well-Known Service Numbers for BPv7); those are NOT mirrored here and would land as a separate slice if needed.
- **Standard**: RFC 3986 (URI Generic Syntax) + RFC 7595 (URI Scheme Registration Procedures)
- **Snapshot date and retrieval time**: see the dataset metadata and `data/provenance.json`.
- **Record count**: read the current `count` and `status_counts` properties in the dataset JSON.
- **Reproducible via**: `scripts/fetch-iana.sh` + `scripts/parse-iana.py`
- **Audit hash**: see `data/SHA256SUMS` row 2

### Record schema (per `records[]` entry)

| field          | type   | description |
|----------------|--------|-------------|
| `registry`     | string | Always `"uri-schemes"`. |
| `name`         | string | Canonical URI scheme name (preserves IANA-listed case). |
| `status`       | string | IANA `<status>` value (`Permanent` / `Provisional` / `Historical`); overridden by `obsolete` if the scheme carries a `(OBSOLETE)` annotation. |
| `annotation`   | string? | Raw IANA annotation when present. |
| `superseded_by`| string? | Replacement when IANA wrote an `in favor of ...` clause. |
| `description`  | string? | IANA's prose description with `<xref>` text expanded to `[label]` placeholders. |
| `references`   | array? | List of `{type, data}` pairs from `<xref>` elements (rfc / person / draft / uri / registry). |

### Notable schema corrections in Slice 1

The pre-Slice-1 mirror truncated 12 URI-scheme descriptions where IANA's `<description>` element nested an `<xref>` (most often a `see [expert-notes]` reference); xref expansion now recovers the full text.

## ECF 7 x 7 coordinates (`data/ecf-coordinates/coordinates.json`)

- **Source**: <https://github.com/technehub-labs/dea-metaframework/blob/main/framework/matrix.md> (file path `framework/matrix.md`)
- **Standard**: ECF (Enterprise Concept Framework), defined by the dea-metaframework repo. The matrix `M = D x S` is the framework's center of gravity; 49 coordinates = 7 Domains x 7 Stages.
- **Snapshot date and retrieval time**: see the dataset metadata and `data/provenance.json`.
- **Coordinate count**: 49 (7 domains x 7 stages), checked against the current snapshot.
- **Reproducible via**: `scripts/fetch-iana.sh` (also fetches the matrix.md) + `scripts/parse-ecf.py`
- **Audit hash**: see `data/SHA256SUMS` row 3



## Path catalogue (`data/paths.tsv`)

- **Source**: derived from `data/media-types/iana-media-types.json` + `data/uri-schemes/iana-uri-schemes.json` at every build (`scripts/_paths.py:load_mirror_rows()` + `write_paths_tsv()`).
- **Schema**: TSV with two tab-separated columns per line:
  - `path` -- the canonical reference identifier (e.g. `application/json`, `https`).
  - `target` -- the per-record HTML URL on this site (e.g. `/media-types/application/json`).
- **Row count**: 2,817 (2,366 media-type rows + 451 URI-scheme rows).
- **Purpose**: machine surface for the `/dea/<path>` redirect layer; lets clients do a single GET+lookup to dereference a canonical identifier instead of fetching the 700KB JSON.
- **Audit hash**: see `data/SHA256SUMS` row 4.
- **Reproducible via**: `scripts/build-html.py` (writes both `data/paths.tsv` and the 2,817 `dea/<path>.html` redirect shims in one pass).

## Authority precedence

If any of the mirrors disagrees with its upstream source, the upstream source wins and the mirror is regenerated. Manual edits to the JSON mirrors are forbidden; the build script regenerates them from the source.

If a consumer of this mirror needs canonical authority, point at the upstream source URL above, not at this mirror.

## Invariants enforced by CI

`scripts/validate-data.py` (run by `bash scripts/build.sh` and by the GitHub Actions `validate-data` workflow) asserts:

1. The IANA media-types count equals 2,366.
2. The IANA URI-schemes count equals 451.
3. The ECF cells count equals 49.
4. There are no case-insensitive duplicate canonical names.
5. Every non-`registered` record carries an `annotation` field.
6. Every record has a corresponding per-record HTML file.
7. `data/SHA256SUMS` matches the on-disk JSON bytes.\n8. `data/provenance.json` verifies dataset, parser, schema and checksum lineage.

Any non-`registered` record whose `superseded_by` cannot be resolved to a canonical `type/subtype` is logged as a warning (raw IANA text is preserved); this catches IANA's own annotation typos without rejecting the mirror.
