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

## Applied CitrusGlaze checks

The household/contract subset has 16 passing tests: 8 contract/exporter tests and 8 synthetic household-model tests. The latter cover scope, person/session isolation, expiry, revocation and unknown attribution. RDFLib 7.6.0 independently parsed the household schema as 196 triples. None of these checks establishes live vendor interoperability or production authorization.

## Harvesting tool v0.2.0

The full suite now has 33 passing tests, including source bounds, role exclusion, schema-only reads, private output, evidence integrity, conflict preservation and immutable review overlays. The generated synthetic and bounded real-local bundles each pass the official OKF v0.3 validator with zero warnings. GitHub source reading and public HF model/dataset/Space metadata were exercised. Live GitLab discovery and PostgreSQL access remain untested here. See the [validation receipt](https://github.com/pierretokns/ontology-bridge/blob/main/examples/harvest-validation.json) and [tool walkthrough](tool.md).
