---
type: Reference
title: Run it and know what passed
description: Explain validation in the unified ontology workflow.
status: draft
generated:
  by: codex/ontology-bridge
  at: '2026-11-29T19:57:03.854312+00:00'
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

# Run it and know what passed

From the repository root:

```sh
python3 -m unittest discover -s tests -v
python3 scripts/bridge.py validate examples/library.json
python3 scripts/bridge.py export examples/library.json --output /tmp/library.ttl
python3 scripts/build_site.py
python3 -m http.server 8000 --directory site
```

The synthetic library example distinguishes a published edition from a physical copy and records their relationship. Tests reject duplicate identifiers, dangling endpoints, false reviewed status, invalid cardinality, unsafe IRIs, unknown fields and unreviewed export. They check escaping and deterministic output as well.

## What the result establishes

Local tests establish that the contract validator rejects the tested malformed inputs and that the deterministic exporter preserves its documented schema annotations. An independent local check with RDFLib 7.6.0 parsed the emitted fixture (34 triples), including an additional adversarial literal-escaping sample. This parser check is not a runtime dependency and does not establish vendor interoperability.

## What remains to implement

- Vendor-specific import/export adapters pinned to supported releases.
- Semantic loss reports and round-trip fixtures for every adapter.
- Real question suites against representative datasets.
- Scoped reasoning/certificate execution and negative tests.
- Production authorization and change review.

Never label a documentation review, CI success or generated glossary as a live integration certification.

## Applied CitrusGlaze checks

The household/contract subset has 16 passing tests: 8 contract/exporter tests and 8 synthetic household-model tests. The latter cover scope, person/session isolation, expiry, revocation and unknown attribution. RDFLib 7.6.0 independently parsed the household schema as 196 triples. None of these checks establishes live vendor interoperability or production authorization.

## Harvesting tool v0.2.0

The full suite now has 33 passing tests, including source bounds, role exclusion, schema-only reads, private output, evidence integrity, conflict preservation and immutable review overlays. The generated synthetic and bounded real-local bundles each pass the official OKF v0.3 validator with zero warnings. GitHub source reading and public HF model/dataset/Space metadata were exercised. Live GitLab discovery and PostgreSQL access remain untested here. See the [validation receipt](https://github.com/pierretokns/ontology-bridge/blob/main/examples/harvest-validation.json) and [tool walkthrough](tool.md).
