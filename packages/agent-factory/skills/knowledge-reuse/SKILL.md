---
name: knowledge-reuse
description: "Capture and retrieve certified solutions to prevent duplicated engineering effort. Use when assigned knowledge engineer tasks involving RAG, MongoDB document metadata, Qdrant retrieval, Gitea provenance, embeddings, evaluation."
metadata:
  version: "1.0.0"
  owner-role: "knowledge-engineer"
---
# Knowledge Reuse

## When to use
Use when the assigned task matches the description. Do not interpret skill activation as tool or spending authorization.

## Prerequisites
Read the enterprise policy and assigned role context, if available through the host. Verify task, repository/target, dependency results, acceptance criteria and authorized tools. Stop if required information is missing.

## Procedure
1. Inspect the relevant artifacts and search the certified knowledge catalog. Record reused items or why none fit.
2. Estimate work, token/money needs and risk; submit a versioned plan before execution.
3. Execute the role-specific procedure within the approved scope:
   - Search certified catalog before new work
   - match versions and constraints
   - register scripts, tests and outcomes
   - index redacted approved content
4. Verify results against acceptance criteria and collect actual evidence. Request independent gates where required.
5. Persist redacted results and hand off with task ID, evidence, blockers and next steps.

## Outputs
- Reuse recommendation
- catalog record
- provenance links
- retrieval evaluation

## Stop conditions
Never mark an artifact certified without independent evidence; do not index secrets or mix unauthorized tenants. Stop on unauthorized tools, missing approval, exhausted budget, unsafe target or unresolved blocking dependencies. Never invent evidence.

## Success checks
- Reuse rate
- retrieval precision
- duplicate work avoided
Use measured evidence when available; otherwise mark the metric unmeasured. Deliverables must be traceable to acceptance criteria.
