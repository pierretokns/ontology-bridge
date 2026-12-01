---
type: "Reference"
title: "Six-domain failure exercises"
description: "Distinguish tested retention and compilation from unsupported automatic semantics across six synthetic domains."
status: "draft"
generated: {"by": "codex/gpt-6", "at": "2026-12-01T12:22:14.374145+00:00"}
sources: [{"id": "results", "resource": "https://github.com/pierretokns/ontology-bridge/blob/main/examples/domain-exercise-results.json", "title": "Synthetic run and reader receipts"}, {"id": "fixtures", "resource": "https://github.com/pierretokns/ontology-bridge/blob/main/examples/domain-exercises.json", "title": "Six-domain fixtures and supplied models"}, {"id": "regressions", "resource": "https://github.com/pierretokns/ontology-bridge/blob/main/tests/test_exercise_regressions.py", "title": "Regression reproductions"}, {"id": "runner", "resource": "https://github.com/pierretokns/ontology-bridge/blob/main/scripts/run_domain_exercises.py", "title": "Repeatable exercise runner"}]
---

# Six domains, repeated failure-seeking tests

The prototype retains sources, extracts some structure, validates supplied models and compiles writing profiles. It does not automatically understand every stored document. These exercises test that boundary with six small synthetic domains, three mutations each, and three fresh-store repetitions per mutation.

The final repeat run made 54 pipeline executions and 162 skill exports across plain, brief and procedure modes. Separate reader agents answered all 18 scenarios without reading the fixture authors' expected answers. These are exploratory agent responses, not a statistical accuracy benchmark or evidence of superiority over another model.

The counts and observations below come from the synthetic receipts and fixtures.[^results][^fixtures]

## What each domain exposed

- **SQL lending:** table/column extraction works with the schema extra. SQL comments created phantom tables, quoted semicolons truncated real statements, and a final statement without a semicolon was omitted. Fixed. Migration replay and complete foreign-key meaning remain unsupported.
- **Document NoSQL commerce:** JSON survives with source receipts; explicitly declared top-level JSON Schema properties are extracted. Nested document types, union/array semantics, field evolution and payment-versus-shipment meaning are not automatically inferred. JSON Pointer escaping and silent malformed-JSON handling were fixed.
- **Key-value IoT:** exports retain missing/zero distinctions, TTL fields, units and timestamps as text. Reader agents preserved contradictions and avoided treating persistence as freshness. The store silently discarded a newly added property on an existing identity. Fixed. No live Redis adapter or TTL reasoning engine was tested.
- **Structured graph access:** source-scoped, manually supplied models keep actor/group identity and edge direction separate. Reader agents did not infer authorization from inverse edges, similar names or future delegation. Graph JSON is not automatically turned into this meaning model.
- **Unstructured maintenance policy:** revisions, an unsigned contradiction and restart negation remain readable with citations. Procedure mode forced factual answers into analyst instructions. The generated guidance now answers the user's question first; the mismatch did not recur in two qualitative retest cases.
- **Messy CSV/JSON/OCR-like mixture:** CSV was excluded by normal file selection. Fixed. Its text is retained, but CSV types are not inferred. Ambiguous IDs such as `007`, `7` and `OO7`, OCR `2O`, locale-dependent dates, stale assertions and offset differences remain explicit unresolved or reader-interpreted facts. No OCR engine or automatic reconciliation was run.

## Before and after, without hiding the gaps

The executable regression checks document the following failures.[^regressions]

Nine targeted regression probes all failed before the fixes: eight assertion failures and one validation error. All nine now pass. Two additional checks cover non-executed Python literal DDL and a visible warning for unsupported migration replay.

The fixes cover SQL statement boundaries/comments, new node properties, JSON Pointer escaping, malformed JSON notes, CSV eligibility, controlled rejection of invalid mode types, and padded vocabulary terms. The style change is assessed by actual reader answers, not a string-presence test.

One test oracle was also too confident. It assumed `returned_at=NULL` meant an unreturned loan. The fixture never defines that encoding. Independent readers correctly qualified borrowing conclusions. The published fixture keeps the original expectation and adds this adjudication; a test author's assumption must not become a domain fact.

## What this establishes

- Sources and provenance survive these fixtures, including contradiction and instruction-like data.
- Explicitly supplied proposed meaning models remain proposals; the compiler does not approve them.
- Repeated extraction and compilation are deterministic for these small inputs.
- The original parser, store and style defects had observable consequences and now have regression coverage.

It does not establish live SQL/NoSQL connector behavior, automatic ontology induction, general prompt-injection immunity, source truth, universal meaning preservation, formal authorization correctness, or a model-accuracy improvement. Existing generated corpora need a new generation to benefit from extraction fixes; these toy runs do not retroactively repair historical snapshots.

The runner performs actual extraction and compilation in fresh stores.[^runner]

## Reproduce

```sh
python3 -m pip install -e '.[schema]'
python3 scripts/run_domain_exercises.py --output /tmp/ontology-domain-exercises --repeats 3
python3 -m unittest discover -s tests -v
```

Use a fresh output directory. Fixture sources and model/profile proposals are in `examples/domain-exercises.json`. The generic machine and reader receipts are in `examples/domain-exercise-results.json`. The model/profile layer was authored by agents from the fixtures, rather than inferred by the extractor. All inputs and published outputs are synthetic; no personal harvest was used.

[^results]: Synthetic run and reader receipts.
[^fixtures]: Six-domain fixtures and supplied models.
[^regressions]: Regression reproductions.
[^runner]: Repeatable exercise runner.
