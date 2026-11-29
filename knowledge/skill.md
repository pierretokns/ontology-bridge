---
type: Reference
title: Agent skill
description: Review agent skill for the unified ontology workflow.
status: draft
generated:
  by: codex/ontology-bridge
  at: '2026-11-29T19:30:00Z'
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
---

# A single reusable agent skill

The `unify-ontologies` skill guides the same workflow: clarify domain terms, select the semantic platform, review canonical handoffs, project with loss accounting and validate behavior.

[Read SKILL.md on GitHub](https://github.com/pierretokns/ontology-bridge/blob/main/skills/unify-ontologies/SKILL.md).

## Use

Copy `skills/unify-ontologies` into the skills directory supported by your agent. For Codex that is normally `~/.codex/skills/`. Alternatively, point an agent directly to the file without installing anything.

Example request: “Use unify-ontologies to model a library catalog, compare NVIDIA and AWS for our database, and propose a reviewed handoff to Open Ontologies. Identify what is tested and what remains a proposal.”

The skill contains concise operational instructions and a bundled reference; it does not install vendor platforms, access data, or authorize deployment. The local bridge commands are optional helpers from this repository.
