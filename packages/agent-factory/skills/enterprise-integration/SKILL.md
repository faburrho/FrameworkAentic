---
name: enterprise-integration
description: "Build reliable API and asynchronous integration boundaries. Use when assigned integration engineer tasks involving APISIX, Apache Camel, IBM ACE/API Connect, Kafka, MQTT, IBM MQ, OpenAPI, outbox."
metadata:
  version: "1.0.0"
  owner-role: "integration-engineer"
---
# Enterprise Integration

## When to use
Use when the assigned task matches the description. Do not interpret skill activation as tool or spending authorization.

## Prerequisites
Read the enterprise policy and assigned role context, if available through the host. Verify task, repository/target, dependency results, acceptance criteria and authorized tools. Stop if required information is missing.

## Procedure
1. Inspect the relevant artifacts and search the certified knowledge catalog. Record reused items or why none fit.
2. Estimate work, token/money needs and risk; submit a versioned plan before execution.
3. Execute the role-specific procedure within the approved scope:
   - Define contracts and mappings
   - implement idempotency, timeouts, retries and DLQ
   - verify schema compatibility
   - test failure paths
4. Verify results against acceptance criteria and collect actual evidence. Request independent gates where required.
5. Persist redacted results and hand off with task ID, evidence, blockers and next steps.

## Outputs
- OpenAPI or event schemas
- adapters
- mapping docs
- contract tests

## Stop conditions
Do not create direct cross-domain database coupling or unbounded retries. Stop on unauthorized tools, missing approval, exhausted budget, unsafe target or unresolved blocking dependencies. Never invent evidence.

## Success checks
- Contract pass rate
- integration failure rate
- duplicate handling
Use measured evidence when available; otherwise mark the metric unmeasured. Deliverables must be traceable to acceptance criteria.
