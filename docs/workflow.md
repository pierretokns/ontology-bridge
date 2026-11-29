# One workflow, explicit handoffs

## 1. Resolve the question

Start with the decisions and questions the system must support. Define nouns with counterexamples: a Work is not an Edition or a physical Copy; a borrower is not an account session. Record the glossary before choosing graph technology.

## 2. Propose bindings

If a semantic platform is needed, use it to propose classes and source mappings. Local reconciliation can stop at reviewed definitions. Assign distinct capabilities: NVIDIA for SQL semantics, AWS for document/federation context, and Palantir-style actions for operational workflows. Compose them where measured benefit warrants the handoff. A generated join is a hypothesis until representative data and edge cases support it.

## 3. Review the canonical contract

For every entity, record identity, grain and evidence. For relationships, record direction and cardinality. For observations, distinguish event time, valid time and ingestion time. Record who reviewed each claim and what source supports it. Unresolved terms remain proposed.

## 4. Project deliberately

Export only reviewed definitions. Record the projection version, input digest and target profile. Preserve original identifiers and provenance; do not silently replace a many-to-many relationship with a single field. Unsupported semantics require an explicit loss report and a decision before production use.

## 5. Validate useful behavior

Run positive and negative questions with expected entities, joins and time scopes. Reject lookalike identifiers from different sources. Check orphan references, duplicate identities, incorrect grain, missing timestamps and disputed assertions. A syntactically valid file can still describe the wrong world.

## 6. Review change and authorization separately

For a formal runtime, inspect the change plan and any skipped or unsupported checks, then verify evidence in the intended scope. A derivation certificate is not an access grant. Review runtime policy independently and test denied paths. Deploy only within the user's authorized scope.

## 7. Retain evidence

Keep source pins, decisions, reviewer identity, input digests, tests, projection losses and rollout results together. Re-review affected mappings when a definition changes. A public knowledge wiki should contain synthetic examples and public sources, not production records.

This workflow is our synthesis. The [source register](sources.md) identifies the upstream documentation behind each tool's role.
