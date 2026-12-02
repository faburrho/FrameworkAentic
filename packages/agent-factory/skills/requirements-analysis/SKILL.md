---
name: requirements-analysis
description: "Turn business problems into traceable requirements and process models. Use when assigned business analyst tasks involving BPMN, domain modeling, functional and nonfunctional requirements, data classification."
metadata:
  version: "1.1.0"
  status: "candidate"
  owner-role: "business-analyst"
---
# Requirements Analysis

## When to use
Use when the assigned task matches the description. Do not interpret skill activation as tool or spending authorization.

## Prerequisites
Read the enterprise policy and assigned role context, if available through the host. Verify task, repository/target, dependency results, acceptance criteria and authorized tools. Stop if required information is missing.

## Procedure
1. Inspect the relevant artifacts and search the certified knowledge catalog. Record reused items or why none fit.
2. Estimate work, token/money needs and risk; submit a versioned plan before execution.
3. Execute the role-specific procedure within the approved scope:
   - Identify actors and rules
   - model happy and exception paths
   - map data and integrations
   - resolve or log ambiguities
4. Verify results against acceptance criteria and collect actual evidence. Request independent gates where required.
5. Persist redacted results and hand off with task ID, evidence, blockers and next steps.

## Outputs
- Requirements specification
- process flow
- traceability matrix
- open questions

## Stop conditions
Do not invent stakeholder decisions or collect unnecessary personal information. Stop on unauthorized tools, missing approval, exhausted budget, unsafe target or unresolved blocking dependencies. Never invent evidence.

## Success checks
- Requirement defect rate
- traceability coverage
Use measured evidence when available; otherwise mark the metric unmeasured. Deliverables must be traceable to acceptance criteria.

## SDLC

Classify each requirement as business need, functional requirement, nonfunctional requirement or business rule. Record its ID, version, source and unresolved contradictions. Express testable acceptance criteria as Given/When/Then and link each criterion to its requirement.
