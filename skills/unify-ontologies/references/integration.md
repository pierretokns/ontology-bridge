# Integration reference

## Roles and primary sources

- Pocock domain modeling: challenge language and retain agreed glossary terms. [Skill](https://github.com/mattpocock/skills/blob/255351f0a1d3a3a1b6fcf87200c1110f5e8c5777/skills/engineering/domain-modeling/SKILL.md). This link follows main; recheck before relying on its exact file conventions.
- NVIDIA Auto Ontology: database semantic compilation and question answering, with Ossie YAML interchange. [Pinned architecture](https://github.com/NVIDIA/auto-ontology/blob/25318762ed36b717b4d87a6826e09ea42fccef3f/docs/architecture.md).
- AWS Context Ontology Accelerator: governed semantic context in an AWS deployment. [Pinned architecture](https://github.com/aws/context-ontology-accelerator/blob/5dd33d7eb21d9af3de8fe4f03558eca992a4104a/external-docs/content/architecture.md).
- Open Ontologies: formal graph operations and supported derivation evidence. [Pinned certificates and limits](https://github.com/fabio-rovai/open-ontologies/blob/ef6e781c71aaccaa35c2a1cd06169f0c862d5769/docs/lean-certificates.md).

Reviewed 2026-11-29 through public documentation. No cross-vendor runtime execution is implied.

## Handoff questions

What does one row/node represent? Which key is stable and in which source namespace? Can two records refer to one entity, and who decides? Is a relationship optional, temporal or many-to-many? Which time is event time versus valid time versus ingestion time? Which evidence supports the claim? What changed, who reviewed it, and which questions would reveal an error?

A library Work, Edition and Copy illustrate different grains: a work can have multiple editions, and an edition multiple copies. A title is a string, not a reliable identity. An edition identifier cannot identify the particular item loaned. A valid join that returns rows does not prove that the business relationship is right.

## Acceptance evidence

Keep source revisions, input digests, mapping decisions, supported profiles, projection losses and actual command outcomes. For certificates, inspect the checker outcome, rule fragment, graph scope, unsupported axioms and unavailable/skipped checks. Do not collapse “not checked” into “passed.” Inspect runtime policy independently.

Our proposed workflow composes these roles; it is not an upstream support statement. A valid Turtle file still needs target import and question tests. If source material conflicts with glossary definitions, expose the conflict before creating equivalence edges.
