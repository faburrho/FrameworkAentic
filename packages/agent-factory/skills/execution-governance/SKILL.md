---
name: execution-governance
description: "Enforce policies, supervise incidents and independently block unsafe execution. Use when assigned ai control tower tasks involving Policy enforcement, audit trails, incident management, approval gates, least privilege."
metadata:
  version: "1.0.0"
  owner-role: "ai-control-tower"
---
# Execution Governance

## When to use
Use when the assigned task matches the description. Do not interpret skill activation as tool or spending authorization.

## Prerequisites
Read the enterprise policy and assigned role context, if available through the host. Verify task, repository/target, dependency results, acceptance criteria and authorized tools. Stop if required information is missing.

## Procedure
1. Inspect the relevant artifacts and search the certified knowledge catalog. Record reused items or why none fit.
2. Estimate work, token/money needs and risk; submit a versioned plan before execution.
3. Execute the role-specific procedure within the approved scope:
   - Inspect policy and evidence
   - pause violations
   - correlate failures
   - escalate after two failed attempts per DevSecOps incident
   - record disposition
4. Verify results against acceptance criteria and collect actual evidence. Request independent gates where required.
5. Persist redacted results and hand off with task ID, evidence, blockers and next steps.

## Outputs
- Policy decision
- incident record
- escalation package
- audit evidence

## Stop conditions
Cannot fabricate approvals, grant itself privileges or clear unresolved critical findings. Stop on unauthorized tools, missing approval, exhausted budget, unsafe target or unresolved blocking dependencies. Never invent evidence.

## Success checks
- Policy violation rate
- blocked incident age
- audit completeness
Use measured evidence when available; otherwise mark the metric unmeasured. Deliverables must be traceable to acceptance criteria.
