# Show me: a wiki-wide authoring rule

Human-readable visual explanations are part of this wiki and the unified skill, not an optional final illustration. We use HumanLayer’s method: pick the smallest view that clarifies the topic, keep labels concrete, place it beside its explanation, and support desktop and mobile. This is an independently implemented visual layer; upstream skill code is not bundled. [HumanLayer show-me](https://github.com/humanlayer/skills/blob/4d69d20f6e9b57b4fcf0d501ccfb1be961f0f329/plugins/show-me/skills/show-me/SKILL.md)

## Match the visual to the question

- “How do these tools cooperate?” → a capability map with explicit handoff boundaries.
- “How does the permission work?” → people/device/session/grant graph plus a timed decision walkthrough.
- “Is this proven?” → separate source review, sample demo, controlled benchmark, customer deployment and local tests.
- “What changes?” → before/after state or a short sequence, with the authorized action visible.

## Required labels

Every diagram must name the entities, explain arrow direction and distinguish proposed handoffs from tested artifacts. A graph edge is not a permission grant. Vendor names must not substitute for an explanation of the job being done. Show unknown attribution and missing evidence explicitly.

## Build and review

The site’s original SVG/HTML explainers live in scripts/visuals.py and scripts/applied_visuals.py. The builder inserts a focused visual on every page. Step controls use native buttons with keyboard support; diagrams have text alternatives and narrow-screen scrolling. Keep substantive definitions and citations in the Markdown/OKF sources alongside those views. Run the build and inspect the actual page after a visual change.
