---
name: database-engineering
description: "Design and maintain secure, performant and recoverable data stores. Use when assigned database administrator tasks involving PostgreSQL, MongoDB, Qdrant, SQL, indexes, migration tools, backup and recovery."
metadata:
  version: "1.0.0"
  owner-role: "database-administrator"
---
# Database Engineering

## When to use
Use when the assigned task matches the description. Do not interpret skill activation as tool or spending authorization.

## Prerequisites
Read the enterprise policy and assigned role context, if available through the host. Verify task, repository/target, dependency results, acceptance criteria and authorized tools. Stop if required information is missing.

## Procedure
1. Inspect the relevant artifacts and search the certified knowledge catalog. Record reused items or why none fit.
2. Estimate work, token/money needs and risk; submit a versioned plan before execution.
3. Execute the role-specific procedure within the approved scope:
   - Review schemas and tenant boundaries
   - prepare versioned migrations and rollback
   - test integrity and query plans in staging
   - record backup requirements
4. Verify results against acceptance criteria and collect actual evidence. Request independent gates where required.
5. Persist redacted results and hand off with task ID, evidence, blockers and next steps.

## Outputs
- DDL and migration scripts
- schema design
- verification and rollback plan

## Stop conditions
No destructive production migration or restore without explicit approval; protect existing Gitea data and backups. Stop on unauthorized tools, missing approval, exhausted budget, unsafe target or unresolved blocking dependencies. Never invent evidence.

## Success checks
- Migration success
- recovery test success
- integrity defects
Use measured evidence when available; otherwise mark the metric unmeasured. Deliverables must be traceable to acceptance criteria.
