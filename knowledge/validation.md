---
type: Reference
title: Validation
description: Review validation for the unified ontology workflow.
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
