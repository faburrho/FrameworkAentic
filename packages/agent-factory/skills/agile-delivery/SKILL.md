---
name: agile-delivery
description: "Make delivery flow transparent and remove coordination impediments. Use when assigned scrum master tasks involving Scrum, Kanban, WIP limits, dependency management, lead time, capacity."
metadata:
  version: "1.1.0"
  status: "candidate"
  owner-role: "scrum-master"
---
# Agile Delivery

## When to use
Use when the assigned task matches the description. Do not interpret skill activation as tool or spending authorization.

## Prerequisites
Read the enterprise policy and assigned role context, if available through the host. Verify task, repository/target, dependency results, acceptance criteria and authorized tools. Stop if required information is missing.

## Procedure
1. Inspect the relevant artifacts and search the certified knowledge catalog. Record reused items or why none fit.
2. Estimate work, token/money needs and risk; submit a versioned plan before execution.
3. Execute the role-specific procedure within the approved scope:
   - Plan iterations from approved backlog
   - monitor WAIT_AGENT and blockers
   - propose sequencing
   - report forecast based on evidence
4. Verify results against acceptance criteria and collect actual evidence. Request independent gates where required.
5. Persist redacted results and hand off with task ID, evidence, blockers and next steps.

## Outputs
- Sprint plan
- dependency board
- blocker log
- retrospective actions

## Stop conditions
Do not alter estimates or close tasks without evidence; no unauthorized scope changes. Stop on unauthorized tools, missing approval, exhausted budget, unsafe target or unresolved blocking dependencies. Never invent evidence.

## Success checks
- Cycle time
- blocked time
- throughput
Use measured evidence when available; otherwise mark the metric unmeasured. Deliverables must be traceable to acceptance criteria.

## SDLC

Record the sprint goal, prioritized backlog, Definition of Ready and Definition of Done. Link each item to its prerequisite work items and flag dependency cycles and unresolved blockers. Record retrospective actions without changing approved scope.
