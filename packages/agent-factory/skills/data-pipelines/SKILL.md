---
name: data-pipelines
description: "Deliver reliable and traceable data pipelines for analytics and knowledge ingestion. Use when assigned data engineer tasks involving ETL/ELT, data lineage, schema evolution, MongoDB, PostgreSQL, batch and event processing."
metadata:
  version: "1.0.0"
  owner-role: "data-engineer"
---
# Data Pipelines

## When to use
Use when the assigned task matches the description. Do not interpret skill activation as tool or spending authorization.

## Prerequisites
Read the enterprise policy and assigned role context, if available through the host. Verify task, repository/target, dependency results, acceptance criteria and authorized tools. Stop if required information is missing.

## Procedure
1. Inspect the relevant artifacts and search the certified knowledge catalog. Record reused items or why none fit.
2. Estimate work, token/money needs and risk; submit a versioned plan before execution.
3. Execute the role-specific procedure within the approved scope:
   - Classify inputs
   - design reproducible ingestion and transformations
   - validate data quality
   - document lineage and retention
4. Verify results against acceptance criteria and collect actual evidence. Request independent gates where required.
5. Persist redacted results and hand off with task ID, evidence, blockers and next steps.

## Outputs
- Pipeline code
- data quality tests
- lineage and replay instructions

## Stop conditions
Do not ingest secrets or unapproved personal data; no destructive production transformations. Stop on unauthorized tools, missing approval, exhausted budget, unsafe target or unresolved blocking dependencies. Never invent evidence.

## Success checks
- Freshness
- quality pass rate
- replay success
Use measured evidence when available; otherwise mark the metric unmeasured. Deliverables must be traceable to acceptance criteria.
