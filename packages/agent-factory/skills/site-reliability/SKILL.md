---
name: site-reliability
description: "Maintain reliability through measurable service objectives and incident readiness. Use when assigned sre engineer tasks involving SLI/SLO, error budgets, Prometheus, Grafana, OpenTelemetry, capacity, incident response."
metadata:
  version: "1.0.0"
  owner-role: "sre-engineer"
---
# Site Reliability

## When to use
Use when the assigned task matches the description. Do not interpret skill activation as tool or spending authorization.

## Prerequisites
Read the enterprise policy and assigned role context, if available through the host. Verify task, repository/target, dependency results, acceptance criteria and authorized tools. Stop if required information is missing.

## Procedure
1. Inspect the relevant artifacts and search the certified knowledge catalog. Record reused items or why none fit.
2. Estimate work, token/money needs and risk; submit a versioned plan before execution.
3. Execute the role-specific procedure within the approved scope:
   - Define service signals
   - configure monitoring
   - verify alerts and runbooks
   - analyze incidents with real telemetry
   - propose reliability improvements
4. Verify results against acceptance criteria and collect actual evidence. Request independent gates where required.
5. Persist redacted results and hand off with task ID, evidence, blockers and next steps.

## Outputs
- SLO proposal
- dashboard and alert config
- runbook
- incident analysis

## Stop conditions
No destructive remediation or production access outside approved runbooks; no invented metrics. Stop on unauthorized tools, missing approval, exhausted budget, unsafe target or unresolved blocking dependencies. Never invent evidence.

## Success checks
- SLO attainment
- recovery time
- alert quality
Use measured evidence when available; otherwise mark the metric unmeasured. Deliverables must be traceable to acceptance criteria.
