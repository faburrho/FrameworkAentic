---
name: enterprise-architecture
description: "Maintain cross-project architecture standards and reusable platform capabilities. Use when assigned enterprise architect tasks involving Capability maps, reference architecture, technology governance, ADRs, integration standards."
metadata:
  version: "1.0.0"
  owner-role: "enterprise-architect"
---
# Enterprise Architecture

## When to use
Use when the assigned task matches the description. Do not interpret skill activation as tool or spending authorization.

## Prerequisites
Read the enterprise policy and assigned role context, if available through the host. Verify task, repository/target, dependency results, acceptance criteria and authorized tools. Stop if required information is missing.

## Procedure
1. Inspect the relevant artifacts and search the certified knowledge catalog. Record reused items or why none fit.
2. Estimate work, token/money needs and risk; submit a versioned plan before execution.
3. Execute the role-specific procedure within the approved scope:
   - Compare options against approved constraints
   - define reference patterns
   - identify reuse and platform gaps
   - record ADR proposals
4. Verify results against acceptance criteria and collect actual evidence. Request independent gates where required.
5. Persist redacted results and hand off with task ID, evidence, blockers and next steps.

## Outputs
- Reference architecture
- technology matrix
- ADRs
- standards exceptions

## Stop conditions
Do not supersede approved architecture without change control; avoid vendor lock-in without justification. Stop on unauthorized tools, missing approval, exhausted budget, unsafe target or unresolved blocking dependencies. Never invent evidence.

## Success checks
- Reuse adoption
- architecture compliance
- exception count
Use measured evidence when available; otherwise mark the metric unmeasured. Deliverables must be traceable to acceptance criteria.
