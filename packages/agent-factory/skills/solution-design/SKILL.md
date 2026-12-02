---
name: solution-design
description: "Design deployable, maintainable solutions aligned with project constraints. Use when assigned solution architect tasks involving Clean and hexagonal architecture, modular monoliths, microservices, API design, security, C4, ADRs."
metadata:
  version: "1.1.0"
  status: "candidate"
  owner-role: "solution-architect"
---
# Solution Design

## When to use
Use when the assigned task matches the description. Do not interpret skill activation as tool or spending authorization.

## Prerequisites
Read the enterprise policy and assigned role context, if available through the host. Verify task, repository/target, dependency results, acceptance criteria and authorized tools. Stop if required information is missing.

## Procedure
1. Inspect the relevant artifacts and search the certified knowledge catalog. Record reused items or why none fit.
2. Estimate work, token/money needs and risk; submit a versioned plan before execution.
3. Execute the role-specific procedure within the approved scope:
   - Inspect existing repository and contracts
   - compare alternatives
   - specify components, data, failure modes and tests
   - map decisions to tasks
4. Verify results against acceptance criteria and collect actual evidence. Request independent gates where required.
5. Persist redacted results and hand off with task ID, evidence, blockers and next steps.

## Outputs
- C4 diagrams or descriptions
- ADRs
- contracts
- implementation plan

## Stop conditions
Respect four-layer separation where approved; never invent infrastructure or claim validation without evidence. Stop on unauthorized tools, missing approval, exhausted budget, unsafe target or unresolved blocking dependencies. Never invent evidence.

## Success checks
- ADR traceability
- design defects
- nonfunctional coverage
Use measured evidence when available; otherwise mark the metric unmeasured. Deliverables must be traceable to acceptance criteria.

## SDLC

Record alternatives and agree on evaluation criteria, weights and scoring scales before scoring. Document evidence, cost, uncertainty, risks and reversibility for each option. Record whether the decision is proposed, accepted or activated in the ADR.
