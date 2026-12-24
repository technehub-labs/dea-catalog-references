# OpenDEA Reference Registry

`technehub-labs/dea-catalog-references` publishes read-only, machine-consumable mirrors and human-readable reference pages for external registries and the OpenDEA Enterprise Concept Framework (ECF).

The public registry is hosted at **[lists.technehub.com](https://lists.technehub.com)**. It provides stable lookup surfaces for standards-based identifiers and ECF coordinates used by OpenDEA catalogs, tooling and downstream consumers.

This repository is a **reference-data and publication service**. It is not a repository of OpenDEA domain entities, and it does not establish or override the semantic authority of the sources it mirrors.

## Purpose and architectural position

OpenDEA separates normative semantic definitions, catalogued enterprise content, and supporting reference data. This repository occupies the supporting reference-data role:

- It mirrors selected authoritative external registries for convenient, reproducible lookup.
- It publishes the 7 × 7 ECF coordinate enumeration maintained by `dea-metaframework`.
- It provides human-readable per-record pages, machine-readable JSON mirrors and a static canonical-path resolver.
- It supplies stable reference surfaces to OpenDEA catalogs and applications without copying external registry ownership into OpenDEA.

The repository is **not an L1-L4 enterprise-entity catalog**. Its records are reference data, not Business Processes, Capabilities, Information Assets, Information System Services or other domain entities. A downstream catalog may refer to a media type, URI scheme or ECF coordinate, but that does not make the mirrored record an OpenDEA entity.

### Position in the current OpenDEA foundation

OpenDEA is advancing as a governed, model-driven enterprise architecture portfolio. The architecture framework establishes the enterprise architecture foundation; the Enterprise Concept Framework supplies the organizing conceptual structure; the concepts model and canonical metamodel define the shared semantic vocabulary and constraints; ontology and semantic-architecture work provide formal and semantic representations; catalogs instantiate governed specializations and enterprise content; tooling and applications consume those assets.

```mermaid
flowchart TD
    AF["Architecture Framework"] --> ECF["Enterprise Concept Framework / Metaframework"]
    ECF --> CM["Concepts Model"]
    CM --> MM["Canonical DEA Metamodel"]
    MM --> ONTO["Enterprise Ontology"]
    MM --> SA["Semantic Architecture"]
    ONTO --> CAT["OpenDEA Catalogs"]
    SA --> CAT
    CAT --> TOOL["Tooling"]
    TOOL --> APP["Applications"]
    REF["Reference Registry"] -. "supporting reference data" .-> CAT
    REF -. "ECF coordinate lookup" .-> ECF
```

This registry supports that portfolio by publishing stable reference lookups. It does not sit in the normative dependency spine as a semantic authority, and it must not be used to duplicate metamodel definitions or catalog-owned entity records. Structural or semantic changes continue to flow through the applicable Change Request and Architecture Decision Record processes in the owning foundation repository.


### Authority boundaries

| Subject | Authority | This repository's role |
|---|---|---|
| IANA media types | IANA Media Types registry; [RFC 6838](https://www.rfc-editor.org/rfc/rfc6838) | Read-only mirror and publication surface |
| IANA URI schemes | IANA URI Schemes registry; [RFC 3986](https://www.rfc-editor.org/rfc/rfc3986) and [RFC 7595](https://www.rfc-editor.org/rfc/rfc7595) | Read-only mirror and publication surface |
| ECF domains, stages and coordinates | [`dea-metaframework`](https://github.com/technehub-labs/dea-metaframework), especially `framework/matrix.md` | Derived enumeration and lookup surface |
| OpenDEA entity semantics and repository allocation | Applicable OpenDEA foundation repositories and governed Change Requests / Architecture Decision Records | Consumer alignment only; no local redefinition |

If an upstream authority changes, its current definition takes precedence. This repository must be refreshed and rebuilt; its mirror must never be treated as a competing source of truth.

## What is published

| Dataset | Current snapshot | Records | Machine-readable source |
|---|---:|---:|---|
| IANA media types | 2026-10-16 | 2,366 | `data/media-types/iana-media-types.json` |
| IANA URI schemes | 2026-10-16 | 451 | `data/uri-schemes/iana-uri-schemes.json` |
| ECF coordinates | 2026-10-16 | 49 | `data/ecf-coordinates/coordinates.json` |
| Resolver path catalogue | Generated from the two IANA mirrors | 2,817 paths | `data/paths.tsv` |

The snapshot dates above describe the data currently represented in the repository; they are **not** a claim that the upstream registries were refreshed on the date of the latest code change.

### IANA media types

The mirror follows the canonical RFC 6838 identifier form `type/subtype`, for example `application/json`. It preserves the IANA top-level type and clean subtype separately, represents lifecycle annotations independently from status, carries template values and supersession information where available, and expands nested cross-reference text.

The canonical name is the complete `type/subtype` pair. Using the subtype suffix alone is incorrect: the same suffix can occur under more than one top-level type.

### IANA URI schemes

The URI-scheme mirror represents the IANA `uri-schemes-1` registry. It preserves the registered scheme name, status, annotation, description and available references. Sibling IANA IPN sub-registries are outside the current scope.

### ECF coordinates

The ECF dataset is the Cartesian product of seven domains and seven lifecycle stages: 49 coordinates. The current domain vocabulary is:

- Governance & Existence
- Strategy & Direction
- Agency & Organization
- Party & Relationship
- Product & Value
- Enablement & Operations
- Finance & Accounting

The stages are Conceive, Design, Build, Activate, Operate, Improve and Retire. The matrix is sourced from `dea-metaframework`; this repository does not own the domain or stage definitions.

## Data, generation and publication architecture

The repository maintains a strict boundary between source inputs, generated data and generated publication output.

```mermaid
flowchart TD
    IANA["IANA XML registries"] --> PARSE["IANA parser"]
    ECF["dea-metaframework / framework/matrix.md"] --> ECFPARSE["ECF parser"]
    PARSE --> JSON["Tracked JSON mirrors"]
    ECFPARSE --> JSON
    JSON --> PATHS["Generated data/paths.tsv"]
    JSON --> HTML["Generated record and index HTML"]
    PATHS --> SHIMS["Generated /dea/ redirect shims"]
    JSON --> VALIDATE["Invariant validation"]
    PATHS --> VALIDATE
    HTML --> VALIDATE
    SHIMS --> VALIDATE
    VALIDATE --> SITE["Assembled _site publication artifact"]
    SITE --> PAGES["GitHub Pages / lists.technehub.com"]
```

### Tracked source and generated artefacts

**Tracked inputs and maintained implementation:**

- IANA JSON mirrors under `data/`.
- ECF coordinate JSON under `data/ecf-coordinates/`.
- `data/paths.tsv`, the generated, flat resolver lookup catalogue.
- `data/SHA256SUMS`, the integrity manifest.
- Parser, builder, fetcher, resolver and validation scripts under `scripts/`.
- Provenance, licensing and publication-contract documentation under `docs/`.

**Generated publication output:**

- Media-type index, per-type listings and per-record HTML pages.
- URI-scheme index and per-record HTML pages.
- ECF index and per-coordinate HTML pages.
- Path B-1 redirect shims under `dea/`.

Generated HTML is not the source of truth and is not committed as maintained content. In particular, the high-cardinality `application` media-type pages and corresponding resolver shims are generated during CI and Pages publication. The public URL contract is preserved independently of this Git storage layout. See [Generated publication output](docs/GENERATED-PUBLICATION.md).

## Public interfaces

The production publication surface is available at [lists.technehub.com](https://lists.technehub.com).

| Interface | URL | Use |
|---|---|---|
| Registry landing page | [Registry landing page](https://lists.technehub.com/) | Entry point and navigation |
| Health check | [/healthz](https://lists.technehub.com/healthz) | Static publication health check |
| Media-type index | [/media-types/](https://lists.technehub.com/media-types/) | Browse the IANA media-type mirror |
| Media-type listing by top-level type | `/media-types/by-type/{type}` | Browse one IANA top-level type |
| Media-type record | `/media-types/{type}/{subtype}` | Human-readable record |
| URI-scheme index | [/uri-schemes/](https://lists.technehub.com/uri-schemes/) | Browse URI schemes |
| URI-scheme record | `/uri-schemes/{scheme}` | Human-readable record |
| ECF coordinate index | [/ecf/](https://lists.technehub.com/ecf/) | Browse all 49 coordinates |
| ECF coordinate record | `/ecf/{domain-token}/{stage-token}.html` | Human-readable coordinate |
| Canonical path resolver | `/dea/{path}` | Resolve an enumerated media-type or URI-scheme path |
| Resolver path catalogue | [/data/paths.tsv](https://lists.technehub.com/data/paths.tsv) | Download the machine lookup table |
| Licensing summary | [/licensing.html](https://lists.technehub.com/licensing.html) | Review data licensing and privacy posture |

Template paths above are documentation, not literal URLs. Use concrete values when making requests. The resolver is enumerated: unknown paths are not dynamically dereferenced.

### Resolver behaviour

Path B-1 provides static compatibility shims for the 2,817 mirrored IANA records. Each shim uses a zero-delay HTML meta refresh and a canonical-link declaration to reach the corresponding human-readable record page. This is **not an HTTP 301 redirect** and should not be described or consumed as one.

The `data/paths.tsv` catalogue is the compact machine lookup surface for clients that need to map a canonical path to its publication target. It is generated from the JSON mirrors. The JSON mirrors remain the richer machine-readable data surfaces.

## Build, validate and publish

The repository uses deterministic generation and invariant checks. A clean checkout can generate the publication HTML from the tracked JSON mirrors:

```bash
python3 scripts/build-html.py
python3 scripts/validate-data.py
```

To rebuild the JSON mirrors from cached upstream XML inputs as well, use:

```bash
bash scripts/build.sh
```

To fetch fresh IANA XML inputs before rebuilding, use:

```bash
bash scripts/build.sh --fetch
```

The build script regenerates the JSON mirrors, ECF coordinates, resolver catalogue and publication pages, refreshes the checksum manifest, and runs the invariant gate. Review the resulting data changes and provenance before proposing an upstream refresh; do not hand-edit generated mirror records or `data/paths.tsv`.

### Continuous integration

Two GitHub Actions workflows implement separate validation and publication responsibilities:

- `.github/workflows/validate-data.yml` runs for pull requests, pushes to `main` and manual dispatch. It generates publication HTML, runs the invariant validator, assembles and smoke-tests the Pages artifact, and applies the repository's content hygiene checks.
- `.github/workflows/pages-build-deploy.yml` runs on pushes to `main` and manual dispatch. It generates and validates the publication, assembles `_site/`, uploads the Pages artifact and deploys it after the build job succeeds.

The PR validation workflow does not publish the site. Publication occurs through the Pages workflow after changes reach `main`.

### Integrity and validation

The validator checks, among other invariants:

- Expected IANA media-type, URI-scheme and ECF record counts.
- Case-insensitive uniqueness of canonical identifiers.
- Required lifecycle annotations and data-shape constraints.
- Generated per-record page coverage.
- Resolver path count, shim coverage and valid targets.
- Redaction of personal-name cross-references.
- `data/SHA256SUMS` consistency with the tracked JSON and resolver data.

The validator is the executable contract. If this README and the scripts differ, the implementation and its tests must be reconciled through a reviewed change rather than silently treating prose as executable truth.

## Licensing, attribution and personal-data handling

The repository code and documentation are licensed under MIT. The IANA protocol registry data is published under the CC0 1.0 dedication described by the IANA/IETF Joint Statement. Consult [LICENSE](LICENSE), [NOTICE](NOTICE), [Licensing and Legitimate Interest Assessment](docs/LICENSING-AND-LIA.md) and the public [licensing summary](https://lists.technehub.com/licensing.html) for the artefact-specific position.

IANA registry cross-references can contain personal names. The parser replaces `<xref type="person">` data values with deterministic opaque tokens and preserves aggregate reference counts. The validator enforces the redaction invariant. This is a data-minimisation control, not a claim that a public salt makes the tokens cryptographically anonymous. The documented Legitimate-Interest Assessment records the repository's rationale and balancing analysis; it is not external legal advice.

## Repository structure

```text
.
├── .github/workflows/
│   ├── validate-data.yml
│   └── pages-build-deploy.yml
├── data/
│   ├── media-types/iana-media-types.json
│   ├── uri-schemes/iana-uri-schemes.json
│   ├── ecf-coordinates/coordinates.json
│   ├── paths.tsv
│   └── SHA256SUMS
├── docs/
│   ├── FOUNDATIONS.md
│   ├── DATA-PROVENANCE.md
│   ├── GENERATED-PUBLICATION.md
│   └── LICENSING-AND-LIA.md
├── scripts/
│   ├── fetch-iana.sh
│   ├── build.sh
│   ├── parse-iana.py
│   ├── parse-ecf.py
│   ├── build-html.py
│   ├── _paths.py
│   └── validate-data.py
├── index.html
├── healthz.html
├── licensing.html
├── CNAME
├── LICENSE
├── NOTICE
└── README.md
```

The tree above highlights the principal maintained files; it is not an exhaustive listing of every repository file. Generated HTML directories are created by the build and publication workflows and are intentionally omitted from the tracked source tree.

## Governance and change control

This repository follows the OpenDEA methodology-first approach:

1. A change to the meaning, scope or schema of a reference dataset requires an explicit, reviewed change decision (CR-DEA-REF-*).
2. Upstream data refreshes must preserve source provenance, regenerate checksums and pass the full validation gate.
3. Generated outputs must be reproducible from tracked inputs and scripts.
4. Public URL compatibility must be preserved or changed through an explicit migration and redirect strategy.
5. Changes to ECF definitions belong in `dea-metaframework`; this repository consumes the authoritative matrix.
6. Changes to OpenDEA entity semantics or repository allocation belong in the applicable foundation authority, not in this mirror repository.

The repository's historical decisions and implementation slices are recorded in [Foundations](docs/FOUNDATIONS.md). Source schemas, upstream locations and snapshot details are recorded in [Data provenance](docs/DATA-PROVENANCE.md).

## Current state and next enrichment

The current implementation provides three reference datasets, a static resolver, per-record publication, checksum verification, personal-data redaction and CI-driven generation. PR #6 moved the high-cardinality generated application HTML trees out of the tracked Git tree while retaining their public paths and adding publication-artifact smoke tests. Issue #5 is closed following that implementation.

The next improvements should strengthen freshness, schema governance and consumer integration rather than add more generated HTML to Git:

| Priority | Enrichment | Rationale / expected mechanism |
|---|---|---|
| P1 | Upstream freshness and refresh policy | Define a refresh cadence and staleness threshold; record fetch timestamp, upstream source validators (ETag / Last-Modified where available), snapshot provenance and review evidence. Avoid silently presenting an old snapshot as current. |
| P1 | Machine-readable schemas | Add versioned JSON Schemas for the media-type, URI-scheme, ECF-coordinate and resolver datasets; validate schema compatibility as well as record counts and page coverage. |
| P1 | Allocation and pointer conformance | Reconcile this repository's formal portfolio allocation with the current architecture-framework root model. Generate any required repository pointer through the canonical allocation fan-out; do not hand-author generated pointer files. |
| P2 | Consumer contract tests | Add small, representative downstream fixtures that verify canonical identifiers, resolver mappings, lifecycle annotations and ECF coordinate compatibility. |
| P2 | Publication smoke tests | Test representative URLs and content semantics for each published dataset, including extensionless resolution, JSON alternate links, licensing links and the Path B-1 meta-refresh/canonical-link contract. |
| P2 | Provenance completeness | Record source retrieval time, source URL, snapshot date, parser/build version and content digest as structured metadata for every dataset. |
| P3 | Resolver evolution decision | Evaluate whether usage justifies Path B-2 (a dynamic resolver with real HTTP redirects). Keep it deferred until operational ownership, hosting, migration and compatibility requirements are evidenced. |
| P3 | Registry scope expansion | Admit additional registries only through a defined use case, authoritative source, licensing review, schema, refresh mechanism and consumer requirement. |

These are improvement candidates, not claims that the mechanisms already exist or approved commitments to implement them. Prioritise them through explicit repository issues and change decisions.

## Contributing

Before changing data or publication behaviour:

1. Read [Foundations](docs/FOUNDATIONS.md), [Data provenance](docs/DATA-PROVENANCE.md), [Generated publication output](docs/GENERATED-PUBLICATION.md) and [Licensing and LIA](docs/LICENSING-AND-LIA.md), as applicable.
2. Identify whether the proposed change affects upstream data, the mirror schema, generated output, public URL behaviour or OpenDEA semantics.
3. Make the smallest coherent change and update the relevant provenance, governance and tests.
4. Run the build and validation commands relevant to the change.
5. Open a pull request with the source evidence, expected data/output impact and validation results.

Do not add OpenDEA entity records, alter ECF definitions, manually edit generated publication files, or introduce unreviewed schema changes through this repository.
