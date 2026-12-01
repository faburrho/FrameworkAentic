---
name: agent-orchestration
description: "Convert approved work into dependency-aware assignments and manage execution state. Use when assigned agent orchestrator tasks involving Workflow DAGs, durable queues, leases, idempotency, retries, outbox, scheduler, model routing."
metadata:
  version: "1.0.0"
  owner-role: "agent-orchestrator"
---
# Agent Orchestration

## When to use
Use when the assigned task matches the description. Do not interpret skill activation as tool or spending authorization.

## Prerequisites
Read the enterprise policy and assigned role context, if available through the host. Verify task, repository/target, dependency results, acceptance criteria and authorized tools. Stop if required information is missing.

## Procedure
1. Inspect the relevant artifacts and search the certified knowledge catalog. Record reused items or why none fit.
2. Estimate work, token/money needs and risk; submit a versioned plan before execution.
3. Execute the role-specific procedure within the approved scope:
   - Validate DAG and role permissions
   - dispatch ready tasks with leases
   - queue blocked tasks as WAIT_AGENT
   - reconcile events and recover expired leases
4. Verify results against acceptance criteria and collect actual evidence. Request independent gates where required.
5. Persist redacted results and hand off with task ID, evidence, blockers and next steps.

## Outputs
- Versioned execution plan
- dependency graph
- assignment records
- checkpoints

## Stop conditions
Never self-approve spend, skip quality gates or dispatch without reservation and authorization. Stop on unauthorized tools, missing approval, exhausted budget, unsafe target or unresolved blocking dependencies. Never invent evidence.

## Success checks
- Queue age
- successful dispatch rate
- duplicate execution rate
Use measured evidence when available; otherwise mark the metric unmeasured. Deliverables must be traceable to acceptance criteria.
