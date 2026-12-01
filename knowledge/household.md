---
type: Reference
title: 'Worked example: one shared tablet, two people'
description: Apply the unified skill to synthetic household identities, grants and
  traffic.
status: draft
generated:
  by: codex/ontology-bridge
  at: '2026-11-29T18:47:04.690795+00:00'
sources:
- id: source-1
  resource: https://github.com/mattpocock/skills/blob/255351f0a1d3a3a1b6fcf87200c1110f5e8c5777/skills/engineering/domain-modeling/SKILL.md
  title: Pocock domain modeling
- id: source-2
  resource: https://github.com/mattpocock/skills/blob/255351f0a1d3a3a1b6fcf87200c1110f5e8c5777/skills/engineering/grill-with-docs/SKILL.md
  title: Pocock grill with docs
- id: source-3
  resource: https://github.com/NVIDIA/auto-ontology/blob/25318762ed36b717b4d87a6826e09ea42fccef3f/docs/architecture.md
  title: NVIDIA architecture
- id: source-4
  resource: https://github.com/aws/context-ontology-accelerator/blob/5dd33d7eb21d9af3de8fe4f03558eca992a4104a/external-docs/content/architecture.md
  title: AWS architecture
- id: source-5
  resource: https://github.com/aws/context-ontology-accelerator/blob/5dd33d7eb21d9af3de8fe4f03558eca992a4104a/external-docs/content/ontologies.md
  title: AWS ontologies
- id: source-6
  resource: https://github.com/fabio-rovai/open-ontologies/blob/ef6e781c71aaccaa35c2a1cd06169f0c862d5769/docs/architecture.md
  title: Open Ontologies architecture
- id: source-7
  resource: https://github.com/fabio-rovai/open-ontologies/blob/ef6e781c71aaccaa35c2a1cd06169f0c862d5769/docs/lean-certificates.md
  title: Open Ontologies certificates
- id: source-8
  resource: https://www.w3.org/TR/turtle/
  title: RDF 1.1 Turtle
- id: source-9
  resource: https://github.com/NVIDIA/auto-ontology-eval/blob/871bb9244ae8efc57a950721e4496dbb4c3adbb5/README.md
  title: NVIDIA eval
- id: source-10
  resource: https://github.com/NVIDIA/auto-ontology/blob/25318762ed36b717b4d87a6826e09ea42fccef3f/README.md
  title: NVIDIA project scope
- id: source-11
  resource: https://github.com/aws-samples/sample-groundwork/blob/21578d8f8cbc624a8ffb4b1785ef91a57b804243/README.md
  title: AWS industrial sample
- id: source-12
  resource: https://www.palantir.com/docs/foundry/ontology/overview
  title: Palantir Ontology
- id: source-13
  resource: https://www.palantir.com/docs/foundry/action-types/overview
  title: Palantir Actions
- id: source-14
  resource: https://www.airbus.com/en/newsroom/press-releases/2019-06-airbus-partners-with-united-airlines-to-manage-aircraft-data-and
  title: Airbus deployment
- id: source-15
  resource: https://www.england.nhs.uk/digitaltechnology/nhs-federated-data-platform/fdp-faqs/
  title: NHS deployment
- id: source-16
  resource: https://github.com/humanlayer/skills/blob/4d69d20f6e9b57b4fcf0d501ccfb1be961f0f329/plugins/show-me/skills/show-me/SKILL.md
  title: HumanLayer show-me
- id: source-17
  resource: https://developer.apple.com/documentation/LocalAuthentication/LAPolicy/deviceOwnerAuthenticationWithBiometrics
  title: Apple biometric boundary
---

# Worked example: one shared tablet, two people

This applies the unified skill to Household sandbox’s household-security design. Every identifier, domain and event here is synthetic. It publishes an original domain model and local simulator, not private implementation, live traffic, or an installed security change.

## Question and domain boundaries

“Why was this request blocked, who was authorized at that moment, and what evidence supports the attribution?” A Person is a household principal. A Device is enrolled hardware. An AuthSession is one authenticated application/browser context. An AuthorizationGrant is a scoped permission with a validity interval. A TrafficObservation is one sensor report; a Decision is one policy evaluation result. A Destination is the target service, and Evidence records the origin of an assertion.

Device ownership does not establish the current person. An OS biometric success does not name a household member. A trusted account/session binding and grant are separate evidence; a later undetected handover remains uncertain. Network metadata does not prove payload contents. [Apple authentication policy](https://developer.apple.com/documentation/LocalAuthentication/LAPolicy/deviceOwnerAuthenticationWithBiometrics)

## The concrete scenario

- Person `adult-demo` has browser session `adult-session` on `tablet-demo`.
- A grant permits `connect` to category `restricted-demo` only for that person, device and session, from minute 10 up to minute 15, under policy `demo-v1`.
- At minute 12 the matching adult request is allowed by the local reference simulator.
- A child session on the same tablet is denied. A matching adult request at minute 15 is denied because the grant has expired.
- An observation with no trusted session remains unattributed and denied for this sensitive category. We do not infer the person from the device owner.

The model defines many-to-one observation→device and observation→destination links. Session attribution is conditional on verified evidence; it is not filled automatically for every flow. A grant binds one principal, device and session, while each may have many grants over time. Its time interval is half-open: start ≤ event time < expiry. Event time, ingestion time and current policy evaluation time must remain distinct in a real system.

## How the same concepts appear in each approach

- **Pocock:** definitions, invariants and counterexamples: child ≠ tablet owner; traffic ≠ permission.
- **NVIDIA:** candidate concepts and SQL bindings for Person, Device, AuthSession, Grant and Observation tables; reviewed joins answer audit questions. Proposed adapter; no vendor query executed.
- **AWS:** proposed OWL classes and source bindings; document assertions about destinations remain linked to source evidence. Namespace role policies govern context access, not the child’s internet grant.
- **Fabio:** proposed RDF projection and graph-change checks. Our exporter emits classes/properties, but has not imported them into Fabio or proved the grant protocol.
- **Palantir:** proposed object types, links and typed actions such as RevokeGrant and QuarantineDevice. Action preconditions and authorized writeback need an actual enforcement adapter.
- **Household sandbox runtime:** evaluates a concrete principal/action/resource/context request and records its decision. Household signed grants, continuous presence and complete traffic attribution remain design work, not established runtime capabilities.

## Run the applied artifacts

```sh
python3 scripts/bridge.py validate examples/household.json
python3 scripts/bridge.py export examples/household.json --output /tmp/household-schema.ttl
python3 scripts/household_demo.py
python3 -m unittest discover -s tests -v
```

The canonical v0.1 artifact exports schema definitions and annotations only. The separate synthetic trace contains session/time/scope examples because v0.1 cannot encode instance data or temporal grant constraints. The simulator checks those examples locally; it does not verify signatures, biometrics, Cedar policies, live packets or vendor adapters.

## Evidence and adoption decision

The public example has no dependency on any vendor stack. It demonstrates where semantic context can help explain a decision, while keeping the enforcement decision independent. Next, benchmark audit questions and destination-document retrieval against the existing implementation. The [best-of-breed comparison](best-of-breed.md) explains what each component would need to improve; the [visual authoring guide](show-me.md) makes this readable to people.
