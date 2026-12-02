---
type: Reference
title: What each approach means
description: Explain comparison in the unified ontology workflow.
status: draft
generated:
  by: codex/ontology-bridge
  at: '2026-11-29T18:47:04.664792+00:00'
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

# What each approach means

These are complementary methods and platforms, with meaningful overlap. This composition is our design judgment, not an upstream compatibility claim.

## Pocock: agree on meaning

Domain modeling challenges ambiguous terms with concrete scenarios, records resolved language in a glossary and keeps implementation decisions separate. It supplies the human agreement that a generated graph cannot infer reliably. It is a design method, not a graph store. [Source](https://github.com/mattpocock/skills/blob/255351f0a1d3a3a1b6fcf87200c1110f5e8c5777/skills/engineering/domain-modeling/SKILL.md)

## NVIDIA: connect semantics to databases

Auto Ontology extracts schemas and enriches terms, attributes and joins through semantic compilation. It stores its ontology and embeddings in Postgres/pgvector and supports Ossie YAML import/export. Its answering agent retrieves context and generates queries. A UI certification mark records review; it is not a formal theorem. [Source](https://github.com/NVIDIA/auto-ontology/blob/25318762ed36b717b4d87a6826e09ea42fccef3f/docs/architecture.md)

## AWS: govern and serve context

Context Ontology Accelerator organizes work into Scan, Model, Metrics and Serve, inside an AWS account. Its ontology model includes classes, properties, relationships and constraints, and supports natural-language querying and graph traversal. Its document/federation capabilities can complement NVIDIA’s SQL semantic layer through reviewed mappings. Measure each contribution and the composition. [Architecture](https://github.com/aws/context-ontology-accelerator/blob/5dd33d7eb21d9af3de8fe4f03558eca992a4104a/external-docs/content/architecture.md), [Ontology model](https://github.com/aws/context-ontology-accelerator/blob/5dd33d7eb21d9af3de8fe4f03558eca992a4104a/external-docs/content/ontologies.md)

## Open Ontologies: govern formal changes

The project provides an RDF/OWL-oriented runtime with plan/apply workflows. Its certificate checker establishes supported derivations from supplied assertions. Acceptance does not establish assertion truth, correct entity identity, or support for every OWL axiom. Scope metadata and checker availability require separate inspection. [Architecture](https://github.com/fabio-rovai/open-ontologies/blob/ef6e781c71aaccaa35c2a1cd06169f0c862d5769/docs/architecture.md), [Certificate limits](https://github.com/fabio-rovai/open-ontologies/blob/ef6e781c71aaccaa35c2a1cd06169f0c862d5769/docs/lean-certificates.md)

## Where they meet

Helix Foundry adds a source-to-graph execution workflow with generated mappings, review and cited queries. We tested its table reader and a local mixed-format ingestion path, then adopted structural views with row lineage in our CLI. Review the [measured Helix evaluation](helix.md) for supported formats, observed failures and the separate model-inference boundary.

Glossary terms become proposed classes and relationships. Database mappings attach evidence to those definitions. A reviewed projection can feed a formal runtime. Question tests check useful behavior; proof checking checks a narrower logical claim. Runtime authorization remains a separate policy decision.

No live Ossie YAML, AWS ontology or Open Ontologies import adapter has been tested in this repository. Our neutral Turtle export is the first small handoff artifact.

## Palantir and best-of-breed composition

Palantir’s Ontology adds operational objects, links and actions. See [capability value and real-world evidence](best-of-breed.md), [Household sandbox worked example](household.md), and [show-me authoring](show-me.md).
