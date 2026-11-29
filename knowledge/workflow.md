---
type: Reference
title: One workflow, explicit handoffs
description: Explain workflow in the unified ontology workflow.
status: draft
generated:
  by: codex/ontology-bridge
  at: '2026-11-29T18:47:04.678116+00:00'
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

# One workflow, explicit handoffs

## 1. Resolve the question

Start with the decisions and questions the system must support. Define nouns with counterexamples: a Work is not an Edition or a physical Copy; a borrower is not an account session. Record the glossary before choosing graph technology.

## 2. Propose bindings

If a semantic platform is needed, use it to propose classes and source mappings. Local reconciliation can stop at reviewed definitions. Assign distinct capabilities: NVIDIA for SQL semantics, AWS for document/federation context, and Palantir-style actions for operational workflows. Compose them where measured benefit warrants the handoff. A generated join is a hypothesis until representative data and edge cases support it.

## 3. Review the canonical contract

For every entity, record identity, grain and evidence. For relationships, record direction and cardinality. For observations, distinguish event time, valid time and ingestion time. Record who reviewed each claim and what source supports it. Unresolved terms remain proposed.

## 4. Project deliberately

Export only reviewed definitions. Record the projection version, input digest and target profile. Preserve original identifiers and provenance; do not silently replace a many-to-many relationship with a single field. Unsupported semantics require an explicit loss report and a decision before production use.

## 5. Validate useful behavior

Run positive and negative questions with expected entities, joins and time scopes. Reject lookalike identifiers from different sources. Check orphan references, duplicate identities, incorrect grain, missing timestamps and disputed assertions. A syntactically valid file can still describe the wrong world.

## 6. Review change and authorization separately

For a formal runtime, inspect the change plan and any skipped or unsupported checks, then verify evidence in the intended scope. A derivation certificate is not an access grant. Review runtime policy independently and test denied paths. Deploy only within the user's authorized scope.

## 7. Retain evidence

Keep source pins, decisions, reviewer identity, input digests, tests, projection losses and rollout results together. Re-review affected mappings when a definition changes. A public knowledge wiki should contain synthetic examples and public sources, not production records.

This workflow is our synthesis. The [source register](sources.md) identifies the upstream documentation behind each tool's role.
