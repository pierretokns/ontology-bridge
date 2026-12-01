---
type: Reference
title: 'Best of breed: assign a job, then measure value'
description: Assess capability value and distinguish benchmarks, demos and deployment
  evidence.
status: draft
generated:
  by: codex/ontology-bridge
  at: '2026-11-29T18:47:04.660938+00:00'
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

# Best of breed: assign a job, then measure value

Best-of-breed composition assigns distinct, testable jobs to complementary capabilities around one reviewed meaning model. Neither vendor name nor a shared graph format guarantees value.

## NVIDIA: stronger candidate for SQL meaning and evaluation

Its concrete contribution is mapping business vocabulary, reusable SQL metrics and join paths to database structure, with answer SQL/lineage and expert review. For Household sandbox this could answer “which denied requests belonged to an expired session?” across evolving event and identity schemas. It becomes useful when repeated natural-language questions suffer from ambiguous terms, joins or grains. For fixed reports over a small schema, reviewed SQL is a useful cheaper baseline. [Project scope](https://github.com/NVIDIA/auto-ontology/blob/25318762ed36b717b4d87a6826e09ea42fccef3f/README.md)

Evidence: its public evaluation harness runs schema-only versus ontology-agent arms, scoring executed SQL. It includes sales sample data, BIRD, a BEAVER subset and FDABench-Lite; interactive query evaluations are separate. The arms differ in tools/context as well as ontology, so gains do not isolate ontology alone. Dataset support is not evidence of production success in every represented industry. We have not rerun these vendor benchmarks or verified a current leaderboard rank. [Evaluation method and datasets](https://github.com/NVIDIA/auto-ontology-eval/blob/871bb9244ae8efc57a950721e4496dbb4c3adbb5/README.md)

## AWS: stronger candidate for mixed-source governed context

Its distinctive scope is documents plus structured sources: ingestion, graph/vector retrieval, OWL/R2RML and SPARQL-to-SQL federation, with namespace roles and Cedar controls in an AWS deployment. It could connect an observed destination to device manuals, supplier disclosures and inventory. It becomes useful when those sources must be queried together with provenance and tenant isolation. Its platform access controls do not implement household browser permissions. [Architecture](https://github.com/aws/context-ontology-accelerator/blob/5dd33d7eb21d9af3de8fe4f03558eca992a4104a/external-docs/content/architecture.md)

Evidence: an AWS sample built on the accelerator supplies synthetic OT security, energy outage, manufacturing and product-quality scenarios. These demonstrate modeling workflows; they are not named production deployments or independent accuracy measurements. This review found no comparable controlled benchmark establishing superiority to NVIDIA or a customer deployment proving household enforcement. That is a limit of the reviewed evidence, not a claim none exists. [Industrial sample](https://github.com/aws-samples/sample-groundwork/blob/21578d8f8cbc624a8ffb4b1785ef91a57b804243/README.md)

## Palantir: yes, an operational Ontology

Foundry has its own Ontology: objects, properties, links, logic and actions, connected to operational applications. Its differentiator is making the model actionable, not merely generating vocabulary. We should borrow the pattern “Device object → Quarantine action → authorized change → audit receipt.” Adopting Foundry itself is a separate proprietary-platform, commercial and integration decision; no free embeddable ontology runtime is established here. [Ontology](https://www.palantir.com/docs/foundry/ontology/overview), [Actions](https://www.palantir.com/docs/foundry/action-types/overview)

Customer-side evidence is stronger for operational deployment: Airbus describes aviation maintenance/data workflows connected to Foundry; NHS England identifies Foundry as the software behind its Federated Data Platform for hospital operations. Those establish use in aviation and healthcare, not a controlled comparison or proof the Ontology alone caused an outcome. No household-security result is established. [Airbus](https://www.airbus.com/en/newsroom/press-releases/2019-06-airbus-partners-with-united-airlines-to-manage-aircraft-data-and), [NHS](https://www.england.nhs.uk/digitaltechnology/nhs-federated-data-platform/fdp-faqs/)

## Our Household sandbox composition

- **Meaning:** Pocock-style definitions and counterexamples; stable IDs and explicit source bindings.
- **SQL insight:** evaluate NVIDIA-style semantic compilation against curated SQL on our questions.
- **Documents and federation:** evaluate AWS-style retrieval/federation when manuals and cloud disclosures must join telemetry.
- **Operational interaction:** adopt Palantir-style objects, typed actions, preconditions and audit; our own UI and policy adapter can implement this pattern.
- **Formal changes:** evaluate Fabio’s supported graph checks for reviewed schema changes.
- **Enforcement:** Household sandbox policy and endpoint/router adapters remain responsible for actual allow/deny behavior.
- **Human understanding:** show-me diagrams and worked examples are part of every modeling/review deliverable.

NVIDIA plus AWS makes sense when a curated SQL semantic catalog and document/federation service each improve a distinct question class. Share stable concept IDs, mapping versions and evidence; give each artifact one owner. Their native formats are not drop-in compatible. We have not built that live bridge.

## When does any of this earn its place?

Start with a read-only, synthetic question suite: attribution, expiry, destination evidence and action audit. Compare curated SQL/document lookup, NVIDIA context, AWS context and a reviewed composition using the same model and data access. Include unanswerable and misleading questions. Record exact correctness, attribution errors, source citations, latency, cost, tenant leakage and maintenance effort. Accept an added component only for measured improvement on its assigned questions without weakening permissions. No vendor currently earns a household deployment recommendation from this review alone.
