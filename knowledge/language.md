---
type: "Reference"
title: "Domain-language profiles"
description: "Compose domain meaning with controlled terminology and an explicitly evolving writing skill."
status: "draft"
generated: {"by": "codex/gpt-6", "at": "2026-12-01T11:57:31.901086+00:00"}
sources: [{"id": "pstack-writing", "resource": "https://github.com/cursor/plugins/blob/43fc4fd50d73f4f32cca95cf8563a4c7b24b80c9/pstack/skills/technical-writing/SKILL.md", "title": "P-stack technical writing"}, {"id": "pstack-reflect", "resource": "https://github.com/cursor/plugins/blob/43fc4fd50d73f4f32cca95cf8563a4c7b24b80c9/pstack/skills/reflect/SKILL.md", "title": "P-stack reflection"}, {"id": "caveman", "resource": "https://github.com/JuliusBrussee/caveman/blob/41d4d9afb04a62a4ced3285326998b44895493b1/skills/caveman/SKILL.md", "title": "Caveman writing skill"}, {"id": "ste", "resource": "https://www.asd-ste100.org/assets/files/ASD-STE100_ISSUE9.pdf", "title": "Official ASD-STE100 Issue 9"}, {"id": "prototype", "resource": "https://github.com/pierretokns/ontology-bridge/blob/main/ontology_bridge/language.py", "title": "Domain-language compiler and regression tests"}]
---

# A writing skill that learns the domain

The ontology defines what a concept means. A language profile defines how to explain that meaning to a reader. The profile can evolve as the domain develops, with explicit revisions, evidence and review. It cannot grant access or change an operational policy.

## What to borrow

- **Poteto/P-stack:** combine a task-specific writing structure with clear terminology, verifiable examples and durable lessons. Its technical-writing skill layers Diátaxis, developer style, STE instruction principles and Global English. Its reflect skill proposes targeted changes from durable experience and keeps transcript instructions untrusted. Borrow these mechanisms without requiring the whole coding-agent orchestration stack. [P-stack writing](https://github.com/cursor/plugins/blob/43fc4fd50d73f4f32cca95cf8563a4c7b24b80c9/pstack/skills/technical-writing/SKILL.md), [P-stack reflection](https://github.com/cursor/plugins/blob/43fc4fd50d73f4f32cca95cf8563a4c7b24b80c9/pstack/skills/reflect/SKILL.md)[^pstack-writing][^pstack-reflect]
- **Caveman:** an optional concise chat presentation. The current upstream skill prioritizes clarity, exact payloads and preserved negation; it also uses STE-like sentence discipline. It exempts persisted documents and procedures from chat compression. Pin the skill version being compared. Do not present claimed token savings as measured results. [Current caveman skill](https://github.com/JuliusBrussee/caveman/blob/41d4d9afb04a62a4ced3285326998b44895493b1/skills/caveman/SKILL.md)[^caveman]
- **ASD-STE100:** controlled terminology and writing rules for unambiguous technical instructions. Issue 9 allows domain technical nouns and verbs under specified rules. A small custom dictionary or style prompt does not establish conformance to the full standard. Our profile is STE-inspired; it does not bundle the standard's dictionary or claim certification. [Official Issue 9](https://www.asd-ste100.org/assets/files/ASD-STE100_ISSUE9.pdf)[^ste]

P-stack controls how work proceeds. The ontology controls meaning. A language profile selects vocabulary and presentation. Authorization remains a separate system. These responsibilities can cooperate without becoming one unrestricted agent prompt.

## One fact, three presentations

Synthetic evidence: a child session made a request on a shared tablet. The grant applies only to an adult session. The observed decision is denied. The citation is `https://example.org/decision/42`.

- **Plain explanation:** “The request was denied because the child session did not match the session in the grant.”
- **Brief chat:** “Denied: session mismatch. The adult grant does not apply.”
- **Procedure:** “Compare the request's session identifier with the grant's session identifier. If they differ, deny the request.”

These are editorial examples, not results from a model benchmark. The same actor, scope, negation and evidence must survive each presentation. A shorter sentence that changes the decision fails, even when it saves tokens. Preserve the citation in the actual answer; it is shared above only to avoid repeating it here.

## How the domain can change

1. Exploration reveals a distinction, such as a delegated session. Record a proposed concept with its source, scope and a counterexample.
2. Compare the proposed meaning with current definitions. Do not treat a frequently used name as an approved equivalence.
3. Review the change under the project's actual policy. A pre-agreed policy can allow low-risk editorial changes automatically. Semantic changes and relaxed safeguards need their own review.
4. Test old and new examples. Check meaning preservation, reader understanding and exact handling of unknown or denied cases.
5. Export a new version, retain the old version and make rollback possible. Newly discovered terminology does not authorize session inheritance.

A learned sentence preference, a new technical term, and permission to change a firewall are three different changes. Keep their review rules separate. Review metadata in this prototype is an asserted record; the compiler does not authenticate the reviewer's identity.

The following prototype behavior comes from the repository implementation.[^prototype]

## Run the prototype

```sh
ontology-bridge language-skill --profile examples/domain-language.json --output /tmp/household-language-v1
```

The result is a private `SKILL.md` and `vocabulary.json`. The source profile is a synthetic example. Output directories are immutable generations; the command refuses an existing destination. The compiler accepts explicit profiles and does not run an automatic harvest-to-approval loop or prove that arbitrary prose preserves meaning.

The unified skill describes how to derive candidate terms from an ontology, inspect their sources and review the language profile. Regression tests cover proposed-term isolation, required review records, ambiguous names, permission-field rejection, non-overwrite behavior and separation of source data from skill instructions. Independent skill forward-testing uses synthetic facts only.

[^pstack-writing]: P-stack technical writing.
[^pstack-reflect]: P-stack reflection.
[^caveman]: Caveman writing skill.
[^ste]: Official ASD-STE100 Issue 9.
[^prototype]: Domain-language compiler and regression tests.
