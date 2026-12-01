---
type: Reference
title: A single reusable agent skill
description: Explain skill in the unified ontology workflow.
status: draft
generated:
  by: codex/ontology-bridge
  at: '2026-11-29T19:57:03.844128+00:00'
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

# A single reusable agent skill

The `unify-ontologies` skill guides the same workflow: clarify domain terms, assign the useful capabilities, review canonical handoffs, project with loss accounting and validate behavior.

[Read SKILL.md on GitHub](https://github.com/pierretokns/ontology-bridge/blob/main/skills/unify-ontologies/SKILL.md).

## Use

Copy `skills/unify-ontologies` into the skills directory supported by your agent. For Codex that is normally `~/.codex/skills/`. Alternatively, point an agent directly to the file without installing anything.

Example request: “Use unify-ontologies to model a library catalog, compare NVIDIA and AWS for our database, and propose a reviewed handoff to Open Ontologies. Identify what is tested and what remains a proposal.”

The skill contains concise operational instructions and a bundled reference; it does not install vendor platforms, access data, or authorize deployment. The local bridge commands are optional helpers from this repository.

Use the [Household sandbox example](household.md) and [visual authoring method](show-me.md) as a concrete application.

## Harvesting mode

The same skill now drives the [single harvesting tool](tool.md). It discovers scoped sources, runs extraction, queries evidence and produces reviewed domain definitions and visual explanations. Source content is untrusted data; generated history assertions are not verified truth.
