# Integration reference

## Roles and primary sources

- Pocock domain modeling: challenge language and retain agreed glossary terms. [Skill](https://github.com/mattpocock/skills/blob/255351f0a1d3a3a1b6fcf87200c1110f5e8c5777/skills/engineering/domain-modeling/SKILL.md). This reference is pinned; recheck when upgrading.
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

## Compose capabilities; distinguish evidence

NVIDIA contributes SQL meaning, joins, metrics and a [controlled evaluation harness](https://github.com/NVIDIA/auto-ontology-eval/blob/871bb9244ae8efc57a950721e4496dbb4c3adbb5/README.md). AWS contributes mixed-source graph/document federation and namespace governance; its [industrial examples](https://github.com/aws-samples/sample-groundwork/blob/21578d8f8cbc624a8ffb4b1785ef91a57b804243/README.md) are synthetic demos. Palantir’s [Ontology](https://www.palantir.com/docs/foundry/ontology/overview) adds operational objects, links and actions. Borrowing a pattern is distinct from purchasing or embedding a platform.

A best-of-breed plan assigns each component an artifact, owner, question class, measured acceptance criterion and fallback. Test overlapping components against each other, and compositions against both individual components. Keep model/tool/data differences explicit in any ablation. Distinguish runnable harness, reported score, independently reproduced result, sample demonstration and named production deployment; none automatically validates household authorization.

HumanLayer [show-me](https://github.com/humanlayer/skills/blob/4d69d20f6e9b57b4fcf0d501ccfb1be961f0f329/plugins/show-me/skills/show-me/SKILL.md) is part of the presentation workflow: make meaning, evidence and review/enforcement boundaries visible beside concise prose.
