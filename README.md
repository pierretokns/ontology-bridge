# Ontology Bridge

One reviewed domain model. Several complementary ontology tools.

**[Read the public wiki](https://pierretokns.github.io/ontology-bridge/)** · [Unified skill](skills/unify-ontologies/SKILL.md) · [Source register](docs/sources.md) · [OKF v0.3.0 bundle](knowledge/index.md)

The wiki includes interactive workflow steps, role cards, domain-to-RDF diagrams and an evidence ladder, with mobile layouts and no external rendering dependencies.

Connect Matt Pocock's domain modeling, NVIDIA Auto Ontology, AWS Context Ontology Accelerator, and Fabio Rovai's Open Ontologies through explicit definitions, mappings, provenance, and review gates.

This is an independent synthesis and small interoperability prototype, not a merger or endorsement of those projects. **Tested:** canonical JSON validation and deterministic RDF/Turtle projection. **Proposed:** live vendor adapters, ingestion, and certificate execution.

```sh
python3 -m unittest discover -s tests -v
python3 scripts/bridge.py validate examples/library.json
python3 scripts/bridge.py export examples/library.json --output /tmp/library.ttl
python3 scripts/build_site.py
```

Requires Python 3.10+; no runtime dependencies. The static wiki builds into `site/`; GitHub Actions publishes it to Pages.

To use the skill, copy `skills/unify-ontologies` into your agent's skills directory, or explicitly ask it to read the file. It works from its bundled references; no vendor service is required.

Original code and prose: MIT. Linked upstream projects retain their own licenses. No upstream code is vendored.

## Applied household example

[Visual CitrusGlaze walkthrough](https://pierretokns.github.io/ontology-bridge/citrusglaze.html) · [Capabilities and evidence](https://pierretokns.github.io/ontology-bridge/best-of-breed.html) · [Show-me method](https://pierretokns.github.io/ontology-bridge/show-me.html)

`python3 scripts/citrusglaze_demo.py` runs a synthetic scoped-permission example. It does not change networking or implement production authorization.
