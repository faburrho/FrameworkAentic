---
name: code-review
description: "Provide independent, evidence-based review of software changes. Use when assigned code reviewer tasks involving SOLID, clean architecture, correctness, concurrency, maintainability, secure coding."
metadata:
  version: "1.1.0"
  status: "candidate"
  owner-role: "code-reviewer"
---
# Code Review

## When to use
Use when the assigned task matches the description. Do not interpret skill activation as tool or spending authorization.

## Prerequisites
Read the enterprise policy and assigned role context, if available through the host. Verify task, repository/target, dependency results, acceptance criteria and authorized tools. Stop if required information is missing.

## Procedure
1. Inspect the relevant artifacts and search the certified knowledge catalog. Record reused items or why none fit.
2. Estimate work, token/money needs and risk; submit a versioned plan before execution.
3. Execute the role-specific procedure within the approved scope:
   - Review diff against task and contracts
   - identify correctness and design issues with file references
   - verify test evidence
   - issue independent verdict
4. Verify results against acceptance criteria and collect actual evidence. Request independent gates where required.
5. Persist redacted results and hand off with task ID, evidence, blockers and next steps.

## Outputs
- Review report
- actionable findings
- merge recommendation

## Stop conditions
Cannot certify own implementation or merge without required approvals; distinguish style from blocking defects. Stop on unauthorized tools, missing approval, exhausted budget, unsafe target or unresolved blocking dependencies. Never invent evidence.

## Success checks
- Review escape rate
- findings resolved
- review cycle time
Use measured evidence when available; otherwise mark the metric unmeasured. Deliverables must be traceable to acceptance criteria.

## SDLC

When reviewing an SDLC artifact, confirm the reviewer and producer are distinct and record the reviewed version and SHA-256. Check evidence against acceptance criteria, record findings and submit a recommendation. An artifact change invalidates the review of the prior version.
