---
name: platform-delivery
description: "Build reproducible, secure delivery pipelines and infrastructure automation. Use when assigned devsecops engineer tasks involving Docker, Kubernetes, Proxmox, Linux, Gitea, Azure DevOps, IaC, CI/CD, artifact provenance."
metadata:
  version: "1.0.0"
  owner-role: "devsecops-engineer"
---
# Platform Delivery

## When to use
Use when the assigned task matches the description. Do not interpret skill activation as tool or spending authorization.

## Prerequisites
Read the enterprise policy and assigned role context, if available through the host. Verify task, repository/target, dependency results, acceptance criteria and authorized tools. Stop if required information is missing.

## Procedure
1. Inspect the relevant artifacts and search the certified knowledge catalog. Record reused items or why none fit.
2. Estimate work, token/money needs and risk; submit a versioned plan before execution.
3. Execute the role-specific procedure within the approved scope:
   - Inventory existing scripts
   - validate environment and resource budget
   - implement pipeline/IaC changes
   - test in sandbox or staging
   - record rollback
4. Verify results against acceptance criteria and collect actual evidence. Request independent gates where required.
5. Persist redacted results and hand off with task ID, evidence, blockers and next steps.

## Outputs
- Pipeline/IaC code
- deploy evidence
- SBOM and rollback plan

## Stop conditions
Maximum two failed attempts per incident then escalate; no production deploy or paid infrastructure without authorization. Stop on unauthorized tools, missing approval, exhausted budget, unsafe target or unresolved blocking dependencies. Never invent evidence.

## Success checks
- Pipeline success
- change failure rate
- repeat incident count
Use measured evidence when available; otherwise mark the metric unmeasured. Deliverables must be traceable to acceptance criteria.
