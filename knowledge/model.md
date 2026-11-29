---
type: Reference
title: Canonical contract v0.1
description: Explain model in the unified ontology workflow.
status: draft
generated:
  by: codex/ontology-bridge
  at: '2026-11-29T18:47:04.667900+00:00'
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
---

# Canonical contract v0.1

This repository's small JSON model is a handoff format for reviewed schema definitions, not an OWL dialect or a universal data catalog.

## Required fields

- `version`: exactly `0.1`.
- `namespace`: absolute HTTPS IRI ending in `/` or `#`.
- `entities`: nonempty array. Each has a unique local `id`, a human `label`, a `definition`, `identity` and `grain`, plus `evidence` and `status`.
- `relations`: array. Each has unique `id`, `label`, `definition`, `from`, `to`, `cardinality`, `evidence` and `status`.
- `evidence`: each item has an absolute HTTPS `source` and nonempty `note`. This is attribution, not automatic verification.
- `status`: `proposed` or `reviewed`. Reviewed entries require a nonempty `reviewed_by`.

Local IDs use letters, digits, underscore and hyphen, beginning with a letter. Entity and relation IDs share one namespace. Relation endpoints must exist. Cardinality is one of `one-to-one`, `one-to-many`, `many-to-one`, `many-to-many`.

## RDF projection

Entities become `rdfs:Class`; relations become `rdf:Property` with declared domain and range. Labels and definitions become literals. Identity, grain, cardinality, status and review attribution remain annotations in the bridge vocabulary. Sources use `rdfs:seeAlso`; evidence notes are preserved.

Cardinality annotations do **not** enforce OWL restrictions or closed-world validation. Entity definitions are schema objects, not individual production records. The exporter rejects proposed entries unless `--allow-proposed` is explicit; draft output is labeled by its status annotations.

There is no importer, round-trip guarantee, inference engine, SQL execution or vendor mapping here yet. Downstream tools need their own import, profile and behavioral tests.

## Time and mappings

The v0.1 schema intentionally omits observations, source-column bindings and temporal assertions. Record those in a separate reviewed mapping document until a future version defines them. Do not pretend a label or `sameAs` edge preserves those semantics.
