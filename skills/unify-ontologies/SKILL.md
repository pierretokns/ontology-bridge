---
name: unify-ontologies
description: Reconcile domain language, semantic data mappings and formal ontology workflows across Pocock domain modeling, NVIDIA Auto Ontology, AWS Context Ontology Accelerator and Open Ontologies. Use when designing or reviewing their handoffs and validation.
---

# Unify Ontologies

Produce one reviewed meaning model and explicit tool handoffs. Read [the integration reference](references/integration.md) for tool roles, public sources and acceptance criteria.

Start with the user's questions and existing glossary. Resolve ambiguous nouns with concrete counterexamples; separate identities, physical objects, accounts, sessions and observations. Keep implementation details out of domain definitions. Record unresolved claims as proposed rather than inventing agreement.

If a semantic mapping platform is needed, choose NVIDIA or AWS according to existing data and deployment constraints. Local glossary reconciliation need not deploy either. They overlap; do not introduce two canonical stores by default. Use Open Ontologies where formal graph change control or supported reasoning evidence is useful. These tools are not interchangeable serialization formats.

For each handoff, specify identity, grain, direction/cardinality, temporal scope, provenance, review status and ownership. Preserve source identifiers. Record unsupported semantics and projection losses. A shared RDF vocabulary does not establish semantic compatibility; do not invent vendor fields or import commands. Consult the pinned target documentation and test the actual adapter.

Separate source review, local artifact tests, live integration tests and proof checks in the result. Test representative questions and negative cases, especially mistaken equivalences, duplicate identifiers, incorrect joins and time scopes. Certificate acceptance concerns supported derivations from assertions, not assertion truth or authorization.

Keep access policy separate from ontology inference. A relationship or inferred class membership must not silently create a runtime grant. Propose deployment within the user's requested scope; this skill does not authorize installing services or publishing data.

Deliver concise definitions, chosen tool roles, mapping/projection contract, unresolved decisions and evidence of tests actually run. Use synthetic public examples when producing public documentation.

If this repository is available, `python3 scripts/bridge.py validate MODEL` and `export MODEL --output FILE` validate/project its v0.1 canonical JSON contract. These are local helpers, not vendor adapters. The skill also works without them.

When explaining the result to people, place a concise diagram next to each complex handoff or distinction. Show tool roles, data movement and review boundaries; label proposed versus tested paths. Prefer a small flow diagram or worked entity example over another paragraph. Make rendered diagrams accessible and usable on narrow screens.
