---
type: Reference
title: Sources and evidence
description: Review sources and evidence for the unified ontology workflow.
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

# Sources and evidence

Reviewed 2026-11-29. Public primary sources; source review is not execution evidence. Commit pins preserve the reviewed versions. Pocock references are also pinned to a reviewed commit.

## Pocock domain modeling

[Pocock domain modeling](https://github.com/mattpocock/skills/blob/255351f0a1d3a3a1b6fcf87200c1110f5e8c5777/skills/engineering/domain-modeling/SKILL.md)

Revision: `255351f0a1d3a3a1b6fcf87200c1110f5e8c5777`. Supports: domain vocabulary, concrete edge cases and glossary discipline.

## Pocock grill with docs

[Pocock grill with docs](https://github.com/mattpocock/skills/blob/255351f0a1d3a3a1b6fcf87200c1110f5e8c5777/skills/engineering/grill-with-docs/SKILL.md)

Revision: `255351f0a1d3a3a1b6fcf87200c1110f5e8c5777`. Supports: interrogate design against existing domain documentation.

## NVIDIA architecture

[NVIDIA architecture](https://github.com/NVIDIA/auto-ontology/blob/25318762ed36b717b4d87a6826e09ea42fccef3f/docs/architecture.md)

Revision: `25318762ed36b717b4d87a6826e09ea42fccef3f`. Supports: semantic compilation, question answering, Ossie YAML.

## AWS architecture

[AWS architecture](https://github.com/aws/context-ontology-accelerator/blob/5dd33d7eb21d9af3de8fe4f03558eca992a4104a/external-docs/content/architecture.md)

Revision: `5dd33d7eb21d9af3de8fe4f03558eca992a4104a`. Supports: Scan, Model, Metrics and Serve.

## AWS ontologies

[AWS ontologies](https://github.com/aws/context-ontology-accelerator/blob/5dd33d7eb21d9af3de8fe4f03558eca992a4104a/external-docs/content/ontologies.md)

Revision: `5dd33d7eb21d9af3de8fe4f03558eca992a4104a`. Supports: classes, properties, constraints and induction.

## Open Ontologies architecture

[Open Ontologies architecture](https://github.com/fabio-rovai/open-ontologies/blob/ef6e781c71aaccaa35c2a1cd06169f0c862d5769/docs/architecture.md)

Revision: `ef6e781c71aaccaa35c2a1cd06169f0c862d5769`. Supports: ontology runtime and change management.

## Open Ontologies certificates

[Open Ontologies certificates](https://github.com/fabio-rovai/open-ontologies/blob/ef6e781c71aaccaa35c2a1cd06169f0c862d5769/docs/lean-certificates.md)

Revision: `ef6e781c71aaccaa35c2a1cd06169f0c862d5769`. Supports: proof scope and acceptance limits.

## RDF 1.1 Turtle

[RDF 1.1 Turtle](https://www.w3.org/TR/turtle/)

Revision: `W3C Recommendation 2014-02-25`. Supports: serialization standard.

## Attribution and limits

This project contains original synthesis and code, not copies of the upstream implementations. NVIDIA and AWS projects publish under Apache-2.0; Open Ontologies publishes under MIT. Check upstream license files before redistributing their artifacts. Pocock's skills are referenced rather than bundled.

No upstream benchmark, security certification, live cross-vendor round trip, or Lean rebuild was performed here. Tests establish only the local canonical contract and exporter behavior described on the validation page.
