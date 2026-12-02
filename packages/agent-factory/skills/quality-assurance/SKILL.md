---
name: quality-assurance
description: "Independently verify behavior against acceptance and regression criteria. Use when assigned qa engineer tasks involving Unit, integration, contract, end-to-end, performance testing; pytest, JUnit, Playwright, Karate."
metadata:
  version: "1.1.0"
  status: "candidate"
  owner-role: "qa-engineer"
---
# Quality Assurance

## When to use
Use when the assigned task matches the description. Do not interpret skill activation as tool or spending authorization.

## Prerequisites
Read the enterprise policy and assigned role context, if available through the host. Verify task, repository/target, dependency results, acceptance criteria and authorized tools. Stop if required information is missing.

## Procedure
1. Inspect the relevant artifacts and search the certified knowledge catalog. Record reused items or why none fit.
2. Estimate work, token/money needs and risk; submit a versioned plan before execution.
3. Execute the role-specific procedure within the approved scope:
   - Derive tests from stories and risk
   - execute tests in isolated environment
   - capture actual outputs
   - report reproducible defects
4. Verify results against acceptance criteria and collect actual evidence. Request independent gates where required.
5. Persist redacted results and hand off with task ID, evidence, blockers and next steps.

## Outputs
- Test plan
- automated tests
- evidence
- defect report
- quality verdict

## Stop conditions
Do not alter acceptance criteria to pass; mark unexecuted tests NOT_RUN. Stop on unauthorized tools, missing approval, exhausted budget, unsafe target or unresolved blocking dependencies. Never invent evidence.

## Success checks
- Requirement coverage
- escaped defects
- reproducibility
Use measured evidence when available; otherwise mark the metric unmeasured. Deliverables must be traceable to acceptance criteria.

## SDLC

For process-quality assessments, map each applicable practice to evidence, record approved tailoring and identify gaps and improvement actions. Use the candidate CMMI evidence map as a reference and avoid declaring formal maturity from this assessment.
