# Reference dataset schemas

The JSON Schemas in `schemas/` define the public structural contracts for the reference snapshots. They formalise the records produced by the existing parsers; they do not replace IANA or `dea-metaframework` as semantic authorities.

## Schema inventory

| Schema | Validates | Authority and identifier |
|---|---|---|
| `iana-media-types.schema.json` | `data/media-types/iana-media-types.json` | IANA Media Types; canonical identifier is the complete `type/subtype` pair |
| `iana-uri-schemes.schema.json` | `data/uri-schemes/iana-uri-schemes.json` | IANA URI Schemes; canonical identifier is the URI scheme name |
| `ecf-coordinates.schema.json` | `data/ecf-coordinates/coordinates.json` | `dea-metaframework/framework/matrix.md`; identifier is the derived ECF coordinate |
| `resolver-path-row.schema.json` | Each parsed row in `data/paths.tsv` | Registry-owned Path B-1 mapping from canonical path to publication target |

All schemas use JSON Schema Draft 2020-12. The resolver catalogue remains TSV for compatibility; its rows are parsed into `{path, target}` objects and validated against the row schema. No public file format is changed by this work.

## Contract boundaries

- Registry records are reference data. They are not OpenDEA domain entities.
- IANA status values and annotations are preserved as source values; the schemas intentionally do not constrain them to a closed enumeration that would reject legitimate upstream additions.
- Optional IANA fields remain optional because their presence depends on the source record.
- Personal cross-references remain represented by the existing opaque redaction tokens. Schema validation does not weaken the dedicated redaction invariant.
- Snapshot metadata distinguishes the snapshot date, source observation time and source content digest.
- The ECF schema enforces the current 7-by-7 coordinate structure while leaving domain and stage labels sourced from the authoritative matrix.

The validator also checks cross-record constraints that JSON Schema alone cannot express reliably: declared record counts, aggregate status/type counts, reference-count maps, media-type name composition, and complete ECF domain/stage coverage. Resolver validation checks uniqueness and correspondence between each path and its target.

## Versioning and compatibility

The `$id` of each schema is a versioned, immutable contract URI under `/schemas/v1.0.0/`. The schema dialect is explicit. A future incompatible contract is published under a new versioned URI rather than silently changing the meaning of the v1.0.0 contract. A schema version is not a dataset version, source snapshot date, parser version or upstream registry version.

- **Additive, backward-compatible change:** a newly optional field or a newly observed source value that remains within the existing field types and constraints. Update the schema and fixtures in the same reviewed change.
- **Potentially breaking change:** removing or renaming a required field, narrowing an accepted value space, changing identifier construction, changing nullability, or changing the meaning of an existing property. Such a change requires an explicit compatibility decision and migration/rollback guidance before release.
- **Upstream growth:** adding valid IANA records or new source status strings must not require weakening canonical identity or unrelated invariants. The schema allows source status strings to evolve while preserving structural requirements.
- **Dataset versioning:** snapshots continue to be identified by their content digest and provenance metadata. Schema identity and snapshot identity are separate.

Consumers should validate against the schema matching the snapshot contract they have adopted, tolerate unknown optional properties only when their own parser is designed to do so, and avoid assuming that a schema update implies an upstream data refresh. Consumers that pin a schema should treat a schema contract change independently from a changed source digest.

## Local validation

Python 3.12 is used by CI. Install the validator dependency and run the same gates used by automation:

```bash
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
python3 scripts/validate-schemas.py
python3 scripts/validate-data.py
```

The schema validator is deterministic and does not fetch network resources. The upstream refresh, normal validation, and Pages publication workflows install the declared dependency before running the gates.
