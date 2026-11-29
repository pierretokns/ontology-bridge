# Canonical contract v0.1

This repository's small JSON model is a handoff format for reviewed schema definitions, not an OWL dialect or a universal data catalog.

## Required fields

- `version`: exactly `0.1`.
- `namespace`: absolute HTTPS IRI ending in `/` or `#`.
- `entities`: nonempty array. Each has a unique local `id`, a human `label`, a `definition`, `identity` and `grain`, plus `evidence` and `status`.
- `relations`: array. Each has unique `id`, `label`, `definition`, `from`, `to`, `cardinality`, `evidence` and `status`.
- `evidence`: each item has an absolute HTTPS `source` and nonempty `note`. This is attribution, not automatic verification.
- `status`: `proposed` or `reviewed`. Reviewed entries require a nonempty `reviewed_by`.

Local IDs use letters, digits, underscore and hyphen, beginning with a letter. Entity and relation IDs share one namespace. Relation endpoints must exist. Cardinality is one of `one-to-one`, `one-to-many`, `many-to-one`, `many-to-many`.

## RDF projection

Entities become `rdfs:Class`; relations become `rdf:Property` with declared domain and range. Labels and definitions become literals. Identity, grain, cardinality, status and review attribution remain annotations in the bridge vocabulary. Sources use `rdfs:seeAlso`; evidence notes are preserved.

Cardinality annotations do **not** enforce OWL restrictions or closed-world validation. Entity definitions are schema objects, not individual production records. The exporter rejects proposed entries unless `--allow-proposed` is explicit; draft output is labeled by its status annotations.

There is no importer, round-trip guarantee, inference engine, SQL execution or vendor mapping here yet. Downstream tools need their own import, profile and behavioral tests.

## Time and mappings

The v0.1 schema intentionally omits observations, source-column bindings and temporal assertions. Record those in a separate reviewed mapping document until a future version defines them. Do not pretend a label or `sameAs` edge preserves those semantics.
