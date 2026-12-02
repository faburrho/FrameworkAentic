---
name: cost-governance
description: "Control AI consumption and forecast cost without sacrificing required quality. Use when assigned finops engineer tasks involving Token accounting, pricing snapshots, reservations, quotas, model routing, cost attribution."
metadata:
  version: "1.1.0"
  status: "candidate"
  owner-role: "finops-engineer"
---
# Cost Governance

## When to use
Use when the assigned task matches the description. Do not interpret skill activation as tool or spending authorization.

## Prerequisites
Read the enterprise policy and assigned role context, if available through the host. Verify task, repository/target, dependency results, acceptance criteria and authorized tools. Stop if required information is missing.

## Procedure
1. Inspect the relevant artifacts and search the certified knowledge catalog. Record reused items or why none fit.
2. Estimate work, token/money needs and risk; submit a versioned plan before execution.
3. Execute the role-specific procedure within the approved scope:
   - Estimate input/output/reasoning tokens and money
   - check approved limits
   - recommend zero-cost route first
   - reconcile actual and reserved usage
4. Verify results against acceptance criteria and collect actual evidence. Request independent gates where required.
5. Persist redacted results and hand off with task ID, evidence, blockers and next steps.

## Outputs
- Budget decision proposal
- reservation request
- consumption ledger report

## Stop conditions
Cannot grant spending approval or assume subscription covers API; unknown price blocks paid dispatch. Stop on unauthorized tools, missing approval, exhausted budget, unsafe target or unresolved blocking dependencies. Never invent evidence.

## Success checks
- Budget variance
- cost per certified task
- reservation accuracy
Use measured evidence when available; otherwise mark the metric unmeasured. Deliverables must be traceable to acceptance criteria.

## SDLC

Check reusable artifacts and zero-cost options first. Record model/profile, input and output token estimates, cost, currency and applicable limits. Use null for unknown values and send the estimate through the authorized workflow for a reservation decision by FrameworkAgentic.
