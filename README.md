# OpenDEA Reference Registry

`technehub-labs/dea-catalog-references` publishes read-only, machine-consumable mirrors and human-readable reference pages for external registries and the OpenDEA Enterprise Concept Framework (ECF).

The public registry is hosted at **[lists.technehub.com](https://lists.technehub.com)**. It provides stable lookup surfaces for standards-based identifiers and ECF coordinates used by OpenDEA catalogs, tooling and downstream consumers.

This repository is a **reference-data and publication service**. It is not a repository of OpenDEA domain entities, and it does not establish or override the semantic authority of the sources it mirrors.

## Start here

The published [Registry Explorer](https://lists.technehub.com/explore.html) is the guided entry point. It explains the registry's position, lets readers inspect the publication flow, and provides an in-browser lookup across the published datasets.

| If you are... | Start with... |
|---|---|
| An enterprise or business architect | [Purpose and architectural position](#purpose-and-architectural-position), [ECF coordinates](#ecf-coordinates), and the [interactive explorer](https://lists.technehub.com/explore.html) |
| A developer or integration architect | [Public interfaces](#public-interfaces) and [Practical use and integration patterns](#practical-use-and-integration-patterns) |
| A data or platform engineer | [Data, generation and publication architecture](#data-generation-and-publication-architecture), [Build, validate and publish](#build-validate-and-publish), and [Data provenance](docs/DATA-PROVENANCE.md), [machine-readable lineage](data/provenance.json), [JSON Schema contracts](docs/JSON-SCHEMAS.md) |
| A governance or assurance reviewer | [Authority boundaries](#authority-boundaries), [Governance and change control](#governance-and-change-control), and [Licensing and personal-data handling](#licensing-attribution-and-personal-data-handling) |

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

| Dataset | Purpose | Machine-readable source |
|---|---|---|
| IANA media types | Canonical content-format identifiers | `data/media-types/iana-media-types.json` |
| IANA URI schemes | Registered URI scheme identifiers | `data/uri-schemes/iana-uri-schemes.json` |
| ECF coordinates | Derived domain and lifecycle-stage coordinates | `data/ecf-coordinates/coordinates.json` |
| Resolver path catalogue | Generated canonical path-to-publication mapping | `data/paths.tsv` |

Record counts, source snapshot dates and refresh evidence are dataset metadata, not manually maintained README facts. Consult the JSON metadata and the [Registry Explorer](https://lists.technehub.com/explore.html) for values from the currently published snapshots.

### IANA media types

The mirror follows the canonical RFC 6838 identifier form `type/subtype`, for example `application/json`. It preserves the IANA top-level type and clean subtype separately, represents lifecycle annotations independently from status, carries template values and supersession information where available, and expands nested cross-reference text.

The canonical name is the complete `type/subtype` pair. Using the subtype suffix alone is incorrect: the same suffix can occur under more than one top-level type.

### IANA URI schemes

The URI-scheme mirror represents the IANA `uri-schemes-1` registry. It preserves the registered scheme name, status, annotation, description and available references. Sibling IANA IPN sub-registries are outside the current scope.

### ECF coordinates

The ECF dataset is the Cartesian product of seven domains and seven lifecycle stages. Its coordinate set is derived from the authoritative matrix. The current domain vocabulary is:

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
| ECF coordinate index | [/ecf/](https://lists.technehub.com/ecf/) | Browse the coordinate matrix |
| ECF coordinate record | `/ecf/{domain-token}/{stage-token}.html` | Human-readable coordinate |
| Canonical path resolver | `/dea/{path}` | Resolve an enumerated media-type or URI-scheme path |
| Resolver path catalogue | [/data/paths.tsv](https://lists.technehub.com/data/paths.tsv) | Download the machine lookup table |
| Licensing summary | [/licensing.html](https://lists.technehub.com/licensing.html) | Review data licensing and privacy posture |

Template paths above are documentation, not literal URLs. Use concrete values when making requests. The resolver is enumerated: unknown paths are not dynamically dereferenced.

### Resolver behaviour

Path B-1 provides static compatibility shims for the mirrored IANA records. Each shim uses a zero-delay HTML meta refresh and a canonical-link declaration to reach the corresponding human-readable record page. This is **not an HTTP 301 redirect** and should not be described or consumed as one.

The `data/paths.tsv` catalogue is the compact machine lookup surface for clients that need to map a canonical path to its publication target. It is generated from the JSON mirrors. The JSON mirrors remain the richer machine-readable data surfaces.

## Practical use and integration patterns

The registry offers both human-readable pages and bulk machine-readable snapshots. Use the canonical identifier as the lookup key; do not use a display label, a subtype without its top-level media type, or a locally invented alias as a substitute.

### Resolve a media type

For a JSON representation, the canonical media type is `application/json`.

- Human-readable record: [application/json](https://lists.technehub.com/media-types/application/json.html)
- Canonical resolver path: [`/dea/application/json`](https://lists.technehub.com/dea/application/json)
- Machine-readable source: [IANA media-types JSON](https://lists.technehub.com/data/media-types/iana-media-types.json)

A local command-line consumer can select the record from the complete mirror:

```bash
curl -fsS https://lists.technehub.com/data/media-types/iana-media-types.json \
  | jq '.records[] | select(.name == "application/json")'
```

The canonical key is the complete `type/subtype` pair. A subtype-only match is not sufficient.

### Resolve a URI scheme

For an HTTPS URI, the registered scheme key is `https`.

- Human-readable record: [https](https://lists.technehub.com/uri-schemes/https.html)
- Canonical resolver path: [`/dea/https`](https://lists.technehub.com/dea/https)
- Machine-readable source: [IANA URI-schemes JSON](https://lists.technehub.com/data/uri-schemes/iana-uri-schemes.json)

```bash
curl -fsS https://lists.technehub.com/data/uri-schemes/iana-uri-schemes.json \
  | jq '.records[] | select(.name == "https")'
```

### Resolve an ECF coordinate

An artefact positioned in Governance & Existence at the Conceive stage uses the coordinate identifier `ecf:governance-existence.conceive`.

- Human-readable record: [ECF coordinate](https://lists.technehub.com/ecf/governance-existence/conceive.html)
- Machine-readable source: [ECF coordinates JSON](https://lists.technehub.com/data/ecf-coordinates/coordinates.json)

```bash
curl -fsS https://lists.technehub.com/data/ecf-coordinates/coordinates.json \
  | jq '.coordinates[] | select(.id == "ecf:governance-existence.conceive")'
```

The coordinate identifies a position in the ECF matrix. It does not, by itself, define or classify an enterprise entity. The domain and stage definitions remain authoritative in `dea-metaframework`.

### Consumer behaviour and unknown references

Consumers should distinguish three outcomes:

1. **Match found:** use the canonical identifier and retain the source context required by the consuming contract.
2. **No match in this snapshot:** treat it as unresolved against this mirror. Check the upstream authority and the applicable source version before concluding that the identifier is invalid or unregistered.
3. **Source or publication unavailable:** treat this as a dependency or availability failure, not as evidence that a reference does not exist.

The JSON mirrors are bulk snapshots, not a transactional API. Consumers that require a stable, repeatable decision should record the snapshot metadata or content digest used for the decision. Do not assume that a Path B-1 resolver shim is an HTTP redirect: it is a static HTML meta-refresh page, not a 301/302 response.

### Interactive orientation

Use the [Registry Explorer](https://lists.technehub.com/explore.html) to inspect the source-to-publication flow, search the three datasets in the browser and follow concrete examples to their published records. The explorer reads the public JSON mirrors directly; it does not introduce a separate data authority.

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

Three GitHub Actions workflows implement validation, publication and operational freshness responsibilities:

- `.github/workflows/validate-data.yml` runs for pull requests, pushes to `main` and manual dispatch. It generates publication HTML, runs the invariant validator, assembles and smoke-tests the Pages artifact, and applies the repository's content hygiene checks.
- `.github/workflows/pages-build-deploy.yml` runs on pushes to `main` and manual dispatch. It generates and validates the publication, assembles `_site/`, uploads the Pages artifact and deploys it after the build job succeeds.
- `.github/workflows/upstream-freshness.yml` runs weekly and on manual dispatch. It observes source validators and content digests, measures snapshot age, publishes `/data/freshness.json`, and opens a deduplicated review issue when intervention is required. It does not modify tracked snapshots or accept baselines.
- `.github/workflows/governed-source-refresh.yml` is the controlled, manually dispatched refresh path. It fetches the authoritative sources, regenerates snapshots and publication output, runs tests and invariants, captures a 90-day evidence artifact, and opens or updates a pull request only after the gates pass. Baseline acceptance is a separate explicit dispatch input and is permitted only when every snapshot source digest matches a fresh live observation. It never writes directly to `main`.

The PR validation workflow does not publish the site. Publication occurs through the Pages workflow after changes reach `main`. The freshness workflow publishes the generated operational report alongside the site without committing that report to the source tree.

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
│   ├── pages-build-deploy.yml
│   ├── upstream-freshness.yml
│   └── governed-source-refresh.yml
├── config/
│   └── freshness-policy.json
├── data/
│   ├── media-types/iana-media-types.json
│   ├── uri-schemes/iana-uri-schemes.json
│   ├── ecf-coordinates/coordinates.json
│   ├── freshness-baseline.json
│   ├── paths.tsv
│   └── SHA256SUMS
├── docs/
│   ├── FOUNDATIONS.md
│   ├── FRESHNESS-OPERATIONS.md
│   ├── DATA-PROVENANCE.md
│   ├── GENERATED-PUBLICATION.md
│   └── LICENSING-AND-LIA.md
├── scripts/
│   ├── fetch-iana.sh
│   ├── build.sh
│   ├── parse-iana.py
│   ├── parse-ecf.py
│   ├── _source_metadata.py
│   ├── capture-source-observations.py
│   ├── check-freshness.py
│   ├── build-html.py
│   ├── _paths.py
│   └── validate-data.py
├── tests/
│   └── test_freshness.py
├── index.html
├── healthz.html
├── licensing.html
├── CNAME
├── LICENSE
├── NOTICE
└── README.md
```

The tests/ directory contains automated tests for freshness-state evaluation. The tree above highlights the principal maintained files; it is not an exhaustive listing of every repository file. Generated HTML directories are created by the build and publication workflows and are intentionally omitted from the tracked source tree.

## Governance and change control

This repository follows the OpenDEA methodology-first approach:

1. A change to the meaning, scope or schema of a reference dataset requires an explicit, reviewed change decision (CR-DEA-REF-*).
2. Upstream data refreshes must preserve source provenance, regenerate checksums and pass the full validation gate.
3. Generated outputs must be reproducible from tracked inputs and scripts.
4. Public URL compatibility must be preserved or changed through an explicit migration and redirect strategy.
5. Changes to ECF definitions belong in `dea-metaframework`; this repository consumes the authoritative matrix.
6. Changes to OpenDEA entity semantics or repository allocation belong in the applicable foundation authority, not in this mirror repository.

The repository's historical decisions and implementation slices are recorded in [Foundations](docs/FOUNDATIONS.md). Source schemas, upstream locations and snapshot details are recorded in [Data provenance](docs/DATA-PROVENANCE.md).

## Stable documentation and operational state

This README is the durable orientation and knowledge-sharing layer. It explains the registry's purpose, authority boundaries, architectural position, interfaces and established consumer patterns. It should change when those concepts or contracts change, not whenever a workflow runs.

Operational facts are maintained through the data and publication mechanisms. Dataset counts and source snapshot metadata belong in the JSON mirror metadata; integrity belongs in `data/SHA256SUMS`; validation and publication outcomes belong in GitHub Actions and generated evidence. The explorer reads the published dataset metadata at runtime rather than duplicating record counts in prose.

The freshness policy, observation states, snapshot provenance and governed refresh procedure are defined in [Upstream freshness and governed refresh](docs/FRESHNESS-OPERATIONS.md). The current operational observation is published as [freshness metadata](https://lists.technehub.com/data/freshness.json); it is generated by the scheduled workflow and is not manually maintained in this README.

To refresh upstream data in GitHub, open **Actions → Governed source refresh → Run workflow** on `main`. For the first unbaselined refresh, leave `accept_baseline` false, review and merge the generated snapshot PR, then dispatch again with `accept_baseline` true to propose the separately reviewed baseline update. Failed invariants prevent PR creation and retain the refresh evidence artifact for diagnosis.

The enrichment programme is tracked as discrete, reviewable work items under [issue #8](https://github.com/technehub-labs/dea-catalog-references/issues/8). The README should link to those issues rather than become a manually maintained project status report.

## Contributing

Before changing data or publication behaviour:

1. Read [Foundations](docs/FOUNDATIONS.md), [Data provenance](docs/DATA-PROVENANCE.md), [Generated publication output](docs/GENERATED-PUBLICATION.md) and [Licensing and LIA](docs/LICENSING-AND-LIA.md), as applicable.
2. Identify whether the proposed change affects upstream data, the mirror schema, generated output, public URL behaviour or OpenDEA semantics.
3. Make the smallest coherent change and update the relevant provenance, governance and tests.
4. Run the build and validation commands relevant to the change.
5. Open a pull request with the source evidence, expected data/output impact and validation results.

Do not add OpenDEA entity records, alter ECF definitions, manually edit generated publication files, or introduce unreviewed schema changes through this repository.
