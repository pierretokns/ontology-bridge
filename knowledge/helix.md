---
type: "Reference"
title: "Helix Foundry evaluation and structural profiling"
description: "Measured source-reader comparison and a bounded local adoption with exact row provenance."
status: "draft"
generated: {"by": "codex/ontology-bridge", "at": "2026-12-02T11:25:08.807280+00:00"}
sources: [{"id": "evaluation", "resource": "https://github.com/pierretokns/ontology-bridge/blob/main/examples/helix-evaluation.json", "title": "Synthetic Helix component and runtime observations"}, {"id": "profiles", "resource": "https://github.com/pierretokns/ontology-bridge/blob/main/examples/table-profile-results.json", "title": "Repeated synthetic structural profiles"}, {"id": "upstream", "resource": "https://github.com/HelixDB/helix-foundry/tree/7f3bd55a80ce461f489e6c1b0d9b9ac218ade4c7", "title": "Pinned Helix Foundry source"}, {"id": "profiler", "resource": "https://github.com/pierretokns/ontology-bridge/blob/main/ontology_bridge/table_profile.py", "title": "Integrated local structural profiler"}]
---

# Helix Foundry: adopt the useful structure, test the engine separately

Helix is relevant to the execution layer: source files and connectors become a proposed ontology, then a loaded graph that can answer questions with lineage. It is not a replacement for agreeing on domain meaning. Our evaluation adopts one useful pattern now: nested structural views with exact source locations. Full model-driven drafting and answering have a separate test boundary. [Upstream overview](https://github.com/HelixDB/helix-foundry/blob/7f3bd55a80ce461f489e6c1b0d9b9ac218ade4c7/README.md)

The following observations distinguish upstream source inspection, executed component tests, repeated local profiles and runtime results.[^evaluation][^profiles][^upstream][^profiler]

## What actually ran

- Source snapshot `7f3bd55a80ce461f489e6c1b0d9b9ac218ade4c7`; source tests used Go 1.27.4. The reader, ontology-agent contract, review-card and review-advice packages passed: 391 named tests/subtests, one opt-in Parquet test skipped. These include in-memory stores and fake agent servers; they are not 391 live model tests.
- Upstream routing and reader tests processed 28 file probes from 18 scenarios across six domains. It read the commerce, key-value and graph record arrays and all three mixed CSV fixtures. Four standalone JSON objects were rejected because they contain no record list. The same objects are accepted as single JSONL records. SQL is unsupported as a file upload; this does not test or disprove Helix's SQL connectors. Markdown/text extension recognition was tested separately from semantic extraction.
- CSV preserved `007` and `7` as distinct strings and retained an ambiguous date verbatim. Numeric cells were converted to numbers. Our adopted profiler keeps every CSV cell as a string, avoiding automatic type coercion. [Executable probe](https://github.com/pierretokns/ontology-bridge/blob/main/scripts/helix-source-probes.py), [reader observations](https://github.com/pierretokns/ontology-bridge/blob/main/examples/helix-evaluation.json)
- An isolated local stack with pinned upstream image digests accepted and finished reading a two-row CSV, two-row JSON file and Markdown policy. Its configured provider was local Ollama with `qwen3:4b`, 65,536 context; no private corpus or paid model API was used. Runtime results are recorded below, separately from component tests.

Helix's JSON reader counts record arrays reachable through object keys; arrays inside those records remain nested fields for the engine's parent/records mappings. Our profiler also emits separate views of these child arrays. Different row totals reflect different grains, not an accuracy win. [JSON reader](https://github.com/HelixDB/helix-foundry/blob/7f3bd55a80ce461f489e6c1b0d9b9ac218ade4c7/backend/document/read/json.go), [nested mapping fixture](https://github.com/HelixDB/helix-foundry/blob/7f3bd55a80ce461f489e6c1b0d9b9ac218ade4c7/mock/fixtures/agent-bundle.json)


## Runtime outcome: ingestion passed, draft incomplete

The mixed-format runtime probe completed all three file reads. It then requested a customer/ticket ontology plus owner/date extraction from the policy. The generation remained `running` when the observer reached its 600-second test window. No completed version was produced within that window; load and cited Ask were not attempted. This is an inconclusive lifecycle test with this local model and configuration, not proof that Helix generally cannot finish or that our bridge answers better. The isolated stack was stopped after the test, with its data preserved.

The installed Ollama server and app binary both reported `0.16.1`. It refused the documented `qwen3.5:4b` download as requiring a newer version. The test therefore used compatible `qwen3:4b`; the existing Ollama service was not upgraded or replaced. The published receipt pins its model digest and the runtime image digests. The source snapshot's component tests and those prebuilt images are separate artifacts.

Decision: adopt the tested local profiling pattern; retain Helix as an optional experimental backend. A future backend adapter needs a completed draft/load/answer run, matched question and identity/conflict tests, and explicit review/lineage round trips before it can be called an improvement.

## What we integrated

```sh
ontology-bridge table-profile orders.json --output /tmp/orders-profile.json
python3 scripts/run_table_profiles.py --output /tmp/table-results.json --repeats 3
```

The local command accepts JSON, JSONL, CSV and TSV. It records raw-byte SHA-256, exact JSON Pointers or physical line spans, parent locations, observed types, presence, missing, null and empty-string counts. Nested array occurrences remain separate. A standalone JSON object is supported as one root row. Values are omitted from the report; source field names remain untrusted data. Read the original source through its hash and locator when an actual value is needed.

Sixteen applicable files passed three repetitions each: 48 profiles with identical outputs. Four standalone objects rejected by Helix's table-file reader are covered. Twelve SQL/prose files stay outside this profiler's scope and retain their existing extraction paths. Those scope exclusions are explicit in the results. [Profiler](https://github.com/pierretokns/ontology-bridge/blob/main/ontology_bridge/table_profile.py), [synthetic results](https://github.com/pierretokns/ontology-bridge/blob/main/examples/table-profile-results.json)

The command fails the entire report for malformed input, duplicate JSON keys, nonfinite numbers, mixed object/scalar record arrays, ambiguous CSV widths/headers or exceeded limits. Empty and scalar arrays are listed explicitly. The default bounds are 2 MB and 10,000 table rows across root and nested views; depth, nodes and fields also have fixed bounds. `coverage.complete` means that supported structural traversal finished within these bounds. It does not mean semantic understanding or complete domain-schema discovery.

This is original standard-library code inspired by the source-view and lineage approach. It is integrated into our CLI and skill workflow; it does not install Helix as a required dependency or silently upload harvested content.

## What a better-informed LLM could gain

Instead of finding a type mismatch inside a long JSON blob, an agent can inspect explicit counts and locate each relevant row. That makes a review question more concrete: should string quantities be parsed, and what should null or missing mean? We tested the observations and source links. We have not measured an LLM answer-quality improvement, automatic identity resolution, unit conversion, temporal reasoning or policy correctness from these profiles.

## Why we did not add a pretend TOML adapter

Helix's stored `agent_bundle` includes ontology/mapping TOML plus draft, questions, status and evaluated-rule counts. Loading also requires a completed generation. Two generated TOML strings alone do not satisfy that lifecycle. Its conflict-review code carries version and transaction checks; a future adapter must preserve those decisions and source lineage rather than promote imported content implicitly. [Generation/load checks](https://github.com/HelixDB/helix-foundry/blob/7f3bd55a80ce461f489e6c1b0d9b9ac218ade4c7/backend/ontologyagent/generator.go), [review settlement](https://github.com/HelixDB/helix-foundry/blob/7f3bd55a80ce461f489e6c1b0d9b9ac218ade4c7/backend/store/foundry_review_settle.go)

The optional CLI-subscription agent host serves the Assistant. It does not replace the configured model provider for drafting and extraction. Local deployment has multiple services and anonymous analytics on by default; evaluation disabled analytics and used loopback-only ports. A local model still needs the documented tool/JSON capabilities and context budget. [Agent host](https://github.com/HelixDB/helix-foundry/blob/7f3bd55a80ce461f489e6c1b0d9b9ac218ade4c7/agent-host/README.md), [local configuration](https://github.com/HelixDB/helix-foundry/blob/7f3bd55a80ce461f489e6c1b0d9b9ac218ade4c7/local/README.md)

[^evaluation]: Synthetic Helix component and runtime observations.
[^profiles]: Repeated synthetic structural profiles.
[^upstream]: Pinned Helix Foundry source.
[^profiler]: Integrated local structural profiler.

## Reproduce the component comparison

Use a disposable checkout at the pinned revision, then run:

```sh
python3 scripts/helix-source-probes.py --upstream /tmp/helix-foundry --fixtures examples/domain-exercises.json --output /tmp/helix-source-results
```

Go must satisfy the upstream module requirement. The runner downloads public Go modules as needed and runs tests, including ephemeral fake loopback servers. It installs a temporary synthetic probe only in that explicit checkout and refuses to replace a different file. These are component tests, without a model or live graph. The probe counts file-routing recognition separately from table reads; SQL connector behavior and prose extraction need other tests.

The built wiki passed internal-link and duplicate-ID checks. No browser surface was enabled for a rendered visual preview during this run.
