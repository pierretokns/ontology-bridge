---
type: Reference
title: A shared language, from meaning to evidence
description: Explain index in the unified ontology workflow.
status: draft
generated:
  by: codex/ontology-bridge
  at: '2026-11-29T19:57:03.823191+00:00'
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

# A shared language, from meaning to evidence

Ontology Bridge makes complementary approaches understandable together. They address different parts of the work: discovering meaning, binding it to data, managing formal knowledge, and checking changes.

## Our singular view

Agree on a domain vocabulary → propose source mappings → review identities and grain → validate a canonical contract → project into the selected runtime → test questions and changes → retain evidence.

The canonical model is the reviewed handoff, not another all-purpose database. Choose one source of truth for each artifact and name its owner.

## Complementary roles

- **Matt Pocock:** sharpen the language before encoding it. [Domain modeling](https://github.com/mattpocock/skills/blob/255351f0a1d3a3a1b6fcf87200c1110f5e8c5777/skills/engineering/domain-modeling/SKILL.md)
- **NVIDIA Auto Ontology:** derive a semantic layer over databases and use it when answering questions. [Architecture](https://github.com/NVIDIA/auto-ontology/blob/25318762ed36b717b4d87a6826e09ea42fccef3f/docs/architecture.md)
- **AWS Context Ontology Accelerator:** build and serve governed semantic context in an AWS deployment. [Architecture](https://github.com/aws/context-ontology-accelerator/blob/5dd33d7eb21d9af3de8fe4f03558eca992a4104a/external-docs/content/architecture.md)
- **Fabio Rovai Open Ontologies:** manage formal graph changes and bounded reasoning evidence. [Architecture](https://github.com/fabio-rovai/open-ontologies/blob/ef6e781c71aaccaa35c2a1cd06169f0c862d5769/docs/architecture.md)

## Start here

Read [the comparison](comparison.md), follow [the unified workflow](workflow.md), inspect [the canonical contract](model.md), and run [the validation recipe](validation.md). The [agent skill](skill.md) applies the same decisions to your own project.

**Available now:** a tested JSON contract, RDF/Turtle exporter, synthetic example and reusable skill. Live vendor adapters are proposed; using RDF does not by itself establish semantic compatibility.

## Apply it

Explore the [Household sandbox worked example](household.md), [best-of-breed capabilities and evidence](best-of-breed.md), and [show-me visual method](show-me.md).

## Run the combined tool

[Harvest sessions, code, schemas and model presence](tool.md) into a local evidence graph, then use the unified skill to resolve meanings and generate a visual OKF wiki. Try the [synthetic interactive demo](https://pierretokns.github.io/ontology-bridge/harvest-demo.html).
