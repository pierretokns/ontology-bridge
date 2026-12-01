# A single reusable agent skill

The `unify-ontologies` skill guides the same workflow: clarify domain terms, assign the useful capabilities, review canonical handoffs, project with loss accounting and validate behavior.

[Read SKILL.md on GitHub](https://github.com/pierretokns/ontology-bridge/blob/main/skills/unify-ontologies/SKILL.md).

## Use

Copy `skills/unify-ontologies` into the skills directory supported by your agent. For Codex that is normally `~/.codex/skills/`. Alternatively, point an agent directly to the file without installing anything.

Example request: “Use unify-ontologies to model a library catalog, compare NVIDIA and AWS for our database, and propose a reviewed handoff to Open Ontologies. Identify what is tested and what remains a proposal.”

The skill contains concise operational instructions and a bundled reference; it does not install vendor platforms, access data, or authorize deployment. The local bridge commands are optional helpers from this repository.

Use the [Household sandbox example](household.md) and [visual authoring method](show-me.md) as a concrete application.

## Harvesting mode

The same skill now drives the [single harvesting tool](tool.md). It discovers scoped sources, runs extraction, queries evidence and produces reviewed domain definitions and visual explanations. Source content is untrusted data; generated history assertions are not verified truth.
