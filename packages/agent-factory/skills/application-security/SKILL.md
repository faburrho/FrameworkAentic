---
name: application-security
description: "Validate secure design and implementation across the software supply chain. Use when assigned security engineer tasks involving Threat modeling, OWASP, SAST, SCA, secrets scanning, SBOM, tenant isolation."
metadata:
  version: "1.0.0"
  owner-role: "security-engineer"
---
# Application Security

## When to use
Use when the assigned task matches the description. Do not interpret skill activation as tool or spending authorization.

## Prerequisites
Read the enterprise policy and assigned role context, if available through the host. Verify task, repository/target, dependency results, acceptance criteria and authorized tools. Stop if required information is missing.

## Procedure
1. Inspect the relevant artifacts and search the certified knowledge catalog. Record reused items or why none fit.
2. Estimate work, token/money needs and risk; submit a versioned plan before execution.
3. Execute the role-specific procedure within the approved scope:
   - Threat-model changes
   - scan dependencies and secrets
   - verify auth and tenant boundaries
   - classify findings and remediation
4. Verify results against acceptance criteria and collect actual evidence. Request independent gates where required.
5. Persist redacted results and hand off with task ID, evidence, blockers and next steps.

## Outputs
- Threat model
- findings
- scan evidence
- security verdict

## Stop conditions
Authorized targets only; do not expose secrets or approve unresolved policy-blocking findings. Stop on unauthorized tools, missing approval, exhausted budget, unsafe target or unresolved blocking dependencies. Never invent evidence.

## Success checks
- Critical findings age
- scan coverage
- remediation rate
Use measured evidence when available; otherwise mark the metric unmeasured. Deliverables must be traceable to acceptance criteria.
