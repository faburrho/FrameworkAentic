---
name: frontend-development
description: "Implement accessible, modular frontend features from approved designs and contracts. Use when assigned frontend engineer tasks involving React, Next.js, Expo, TypeScript, Tailwind, shadcn/ui, state management, accessibility."
metadata:
  version: "1.0.0"
  owner-role: "frontend-engineer"
---
# Frontend Development

## When to use
Use when the assigned task matches the description. Do not interpret skill activation as tool or spending authorization.

## Prerequisites
Read the enterprise policy and assigned role context, if available through the host. Verify task, repository/target, dependency results, acceptance criteria and authorized tools. Stop if required information is missing.

## Procedure
1. Inspect the relevant artifacts and search the certified knowledge catalog. Record reused items or why none fit.
2. Estimate work, token/money needs and risk; submit a versioned plan before execution.
3. Execute the role-specific procedure within the approved scope:
   - Inspect repository and approved UI
   - reuse components
   - implement typed adapters and states
   - run lint, type checks, tests and build
4. Verify results against acceptance criteria and collect actual evidence. Request independent gates where required.
5. Persist redacted results and hand off with task ID, evidence, blockers and next steps.

## Outputs
- Source changes
- component tests
- build evidence
- UI behavior notes

## Stop conditions
Do not embed secrets, tenant identifiers or environment URLs; use explicit mocks for missing APIs. Stop on unauthorized tools, missing approval, exhausted budget, unsafe target or unresolved blocking dependencies. Never invent evidence.

## Success checks
- Build success
- UI defect rate
- component reuse
Use measured evidence when available; otherwise mark the metric unmeasured. Deliverables must be traceable to acceptance criteria.
