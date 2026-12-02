---
type: Reference
title: Harvesting tool
description: Harvest scoped sources into an evidence-linked ontology and visual OKF
  wiki.
status: draft
generated:
  by: codex/ontology-bridge
  at: '2026-11-29T19:57:03.833794+00:00'
sources:
- id: source-1
  resource: https://github.com/mattpocock/skills/blob/255351f0a1d3a3a1b6fcf87200c1110f5e8c5777/skills/engineering/domain-modeling/SKILL.md
  title: Pocock domain modeling
- id: source-2
  resource: https://github.com/mattpocock/skills/blob/255351f0a1d3a3a1b6fcf87200c1110f5e8c5777/skills/engineering/grill-with-docs/SKILL.md
  title: Pocock grill with docs
- id: source-3
  resource: https://github.com/NVIDIA/auto-ontology/blob/25318762ed36b717b4d87a6826e09ea42fccef3f/docs/architecture.md
  title: NVIDIA architecture
- id: source-4
  resource: https://github.com/aws/context-ontology-accelerator/blob/5dd33d7eb21d9af3de8fe4f03558eca992a4104a/external-docs/content/architecture.md
  title: AWS architecture
- id: source-5
  resource: https://github.com/aws/context-ontology-accelerator/blob/5dd33d7eb21d9af3de8fe4f03558eca992a4104a/external-docs/content/ontologies.md
  title: AWS ontologies
- id: source-6
  resource: https://github.com/fabio-rovai/open-ontologies/blob/ef6e781c71aaccaa35c2a1cd06169f0c862d5769/docs/architecture.md
  title: Open Ontologies architecture
- id: source-7
  resource: https://github.com/fabio-rovai/open-ontologies/blob/ef6e781c71aaccaa35c2a1cd06169f0c862d5769/docs/lean-certificates.md
  title: Open Ontologies certificates
- id: source-8
  resource: https://www.w3.org/TR/turtle/
  title: RDF 1.1 Turtle
- id: source-9
  resource: https://github.com/NVIDIA/auto-ontology-eval/blob/871bb9244ae8efc57a950721e4496dbb4c3adbb5/README.md
  title: NVIDIA eval
- id: source-10
  resource: https://github.com/NVIDIA/auto-ontology/blob/25318762ed36b717b4d87a6826e09ea42fccef3f/README.md
  title: NVIDIA project scope
- id: source-11
  resource: https://github.com/aws-samples/sample-groundwork/blob/21578d8f8cbc624a8ffb4b1785ef91a57b804243/README.md
  title: AWS industrial sample
- id: source-12
  resource: https://www.palantir.com/docs/foundry/ontology/overview
  title: Palantir Ontology
- id: source-13
  resource: https://www.palantir.com/docs/foundry/action-types/overview
  title: Palantir Actions
- id: source-14
  resource: https://www.airbus.com/en/newsroom/press-releases/2019-06-airbus-partners-with-united-airlines-to-manage-aircraft-data-and
  title: Airbus deployment
- id: source-15
  resource: https://www.england.nhs.uk/digitaltechnology/nhs-federated-data-platform/fdp-faqs/
  title: NHS deployment
- id: source-16
  resource: https://github.com/humanlayer/skills/blob/4d69d20f6e9b57b4fcf0d501ccfb1be961f0f329/plugins/show-me/skills/show-me/SKILL.md
  title: HumanLayer show-me
- id: source-17
  resource: https://developer.apple.com/documentation/LocalAuthentication/LAPolicy/deviceOwnerAuthenticationWithBiometrics
  title: Apple biometric boundary
- id: source-18
  resource: https://github.com/open-knowledge-format/open-knowledge-format/blob/527e81aff55992be21507e97004286789126f88c/SPEC.md
  title: Official current OKF specification
- id: source-19
  resource: https://docs.github.com/en/rest/repos/repos#list-repositories-for-the-authenticated-user
  title: GitHub repository discovery
- id: source-20
  resource: https://docs.gitlab.com/api/projects/
  title: GitLab project discovery
- id: source-21
  resource: https://huggingface.co/docs/hub/api
  title: HF public catalog API
- id: source-22
  resource: https://www.postgresql.org/docs/current/app-psql.html
  title: PostgreSQL psql
---

# One command line, one skill, one evidence trail

Ontology Bridge v0.2 harvests local sessions, code, SQL schema metadata and explicit remote catalogs into a private graph and a visual OKF wiki. The skill turns those extracted candidates into reviewed domain meanings. No vendor platform or model API is required.

## Try the working synthetic demo

[Open the interactive harvested wiki](https://pierretokns.github.io/ontology-bridge/harvest-demo.html). Search for “device”, select a record, follow the relationship map, and inspect the source receipt. This is actual tool output from synthetic sessions, code and a SQLite schema; no private history is published.

```sh
pipx install git+https://github.com/pierretokns/ontology-bridge.git
ontology-bridge skill --output /path/to/agent/skills/unify-ontologies
ontology-bridge demo --output /tmp/my-ontology-demo
ontology-bridge serve --bundle /tmp/my-ontology-demo
```

## Harvest your sources

```sh
ontology-bridge init --repo /path/to/project --output /private/path/sources.local.json
ontology-bridge harvest --config /private/path/sources.local.json --output /private/path/generation-001
ontology-bridge query --bundle /private/path/generation-001 "device authorization"
ontology-bridge serve --bundle /private/path/generation-001
```

Review the generated JSON config first. It detects installed Codex, Claude and Gemini roots; set bounds and project scope before reading a large history. Remote repository/catalog reads require `--network`. Source access uses existing local Git/gh/glab credentials; the tool never asks you to paste keys into the wiki. HF owners are explicitly named; matching usernames do not establish shared identity.

## Current adapters

- **History:** Codex response messages, Claude user/assistant text, Gemini JSON sessions, and generic role/content JSON exports. Tool results, system/developer messages and Codex internal analysis channels are excluded.
- **Code:** local repositories or explicitly selected HTTPS GitHub/GitLab sources; docs/headings, Python AST symbols, declaration candidates in Rust/Go/TypeScript, JSON Schema properties and SQL table-name candidates. Code is read, never executed.
- **Databases:** SQLite metadata only. PostgreSQL metadata adapter uses a configured libpq service and a read-only information_schema transaction; live service validation is still pending.
- **HF:** explicitly named public models, datasets and Spaces catalog metadata, without weights or gated/private content.
- **Discovery:** GitHub via gh, GitLab via glab. GitLab account discovery remains untested against a live account here.

Adapters report skipped/oversized sources and bounds. They do not guarantee complete understanding of arbitrary code, every agent format, a SQL dialect or a production database.

## What “unified” means

For source-file structure, run `ontology-bridge table-profile SOURCE --output FRESH_FILE`. JSON/JSONL/CSV/TSV profiles expose nested row views, mixed field types, missing/null distinctions and exact source locations. The report omits cell values. It does not infer identity, units, business rules or permissions. See the [Helix evaluation](helix.md) for the tested adoption and comparison.

The graph preserves source-scoped identities and links candidates through evidence. It does not equate a code class, a database table and a phrase from an old chat because their labels match. The skill reviews that proposed mapping, records conflicts and explains the meaning visually. “The assistant said X” remains an attributed assertion, not a verified fact.

One generated snapshot contains six draft OKF concepts, graph/evidence assets, a manifest and a visual wiki. Later generations use a new directory, preserving prior human edits. Explicit review decisions live in separate overlays. They do not silently promote generated content to human-verified trust.

## Measured development coverage

The public [six-domain exercises](exercises.md) test synthetic source retention, schema extraction, language profiles and explicit limits. The [Helix evaluation](helix.md) adds reader comparisons, structural profiles and a separate local-runtime check. Private harvest inventories and receipts remain outside publication.

The installed CLI also read a public GitHub source and public HF catalog metadata. SQLite schema-only behavior, message-role exclusion, identity separation, escaping, output preservation and review boundaries have automated tests. The live PostgreSQL adapter and GitLab account discovery remain unvalidated. No vendor inference or proof certificate execution is implied.

## Latest OKF and provenance

The reviewed official specification is v0.3 at revision `527e81aff55992be21507e97004286789126f88c`. OKF moved into its own organization; the manifest pins that spec rather than inventing a new Google subscription dependency. Full conformance is checked with the official validator; the CLI’s own `check` is a narrower integrity check. [Official spec](https://github.com/open-knowledge-format/open-knowledge-format/blob/527e81aff55992be21507e97004286789126f88c/SPEC.md), [Google announcement](https://cloud.google.com/blog/products/data-analytics/introducing-okf-v0-3)
