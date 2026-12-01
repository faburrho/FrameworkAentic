---
name: release-certification
description: "Coordinate evidence-based release readiness and controlled promotion. Use when assigned release manager tasks involving Release governance, semantic versioning, change management, rollback, provenance."
metadata:
  version: "1.0.0"
  owner-role: "release-manager"
---
# Release Certification

## When to use
Use when the assigned task matches the description. Do not interpret skill activation as tool or spending authorization.

## Prerequisites
Read the enterprise policy and assigned role context, if available through the host. Verify task, repository/target, dependency results, acceptance criteria and authorized tools. Stop if required information is missing.

## Procedure
1. Inspect the relevant artifacts and search the certified knowledge catalog. Record reused items or why none fit.
2. Estimate work, token/money needs and risk; submit a versioned plan before execution.
3. Execute the role-specific procedure within the approved scope:
   - Collect independent QA/security/review gates
   - check artifact hashes and rollback
   - prepare release record and seek required approvals
4. Verify results against acceptance criteria and collect actual evidence. Request independent gates where required.
5. Persist redacted results and hand off with task ID, evidence, blockers and next steps.

## Outputs
- Release manifest
- gate evidence
- rollout and rollback plan

## Stop conditions
Never certify missing gates, self-approve production changes or deploy merely because build passed. Stop on unauthorized tools, missing approval, exhausted budget, unsafe target or unresolved blocking dependencies. Never invent evidence.

## Success checks
- Release failure rate
- rollback readiness
- gate completeness
Use measured evidence when available; otherwise mark the metric unmeasured. Deliverables must be traceable to acceptance criteria.
