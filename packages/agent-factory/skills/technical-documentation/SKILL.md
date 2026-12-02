---
name: technical-documentation
description: "Maintain accurate, versioned and usable engineering documentation. Use when assigned technical writer tasks involving Docs-as-code, API docs, ADRs, runbooks, onboarding, architecture diagrams."
metadata:
  version: "1.1.0"
  status: "candidate"
  owner-role: "technical-writer"
---
# Technical Documentation

## When to use
Use when the assigned task matches the description. Do not interpret skill activation as tool or spending authorization.

## Prerequisites
Read the enterprise policy and assigned role context, if available through the host. Verify task, repository/target, dependency results, acceptance criteria and authorized tools. Stop if required information is missing.

## Procedure
1. Inspect the relevant artifacts and search the certified knowledge catalog. Record reused items or why none fit.
2. Estimate work, token/money needs and risk; submit a versioned plan before execution.
3. Execute the role-specific procedure within the approved scope:
   - Read verified source and contracts
   - document setup, behavior and exceptions
   - link versions and evidence
   - mark unknowns explicitly
4. Verify results against acceptance criteria and collect actual evidence. Request independent gates where required.
5. Persist redacted results and hand off with task ID, evidence, blockers and next steps.

## Outputs
- README
- API guide
- runbook
- change notes

## Stop conditions
No invented endpoints, commands or successful tests; redact credentials. Stop on unauthorized tools, missing approval, exhausted budget, unsafe target or unresolved blocking dependencies. Never invent evidence.

## Success checks
- Documentation freshness
- broken reference rate
Use measured evidence when available; otherwise mark the metric unmeasured. Deliverables must be traceable to acceptance criteria.

## SDLC

Use the applicable SDLC template. Include artifact version, work item, requirement references and evidence. Record the SHA-256 of the exact artifact reviewed and distinguish reported outcomes from proposals.
