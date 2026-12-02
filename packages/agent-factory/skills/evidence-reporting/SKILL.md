---
name: evidence-reporting
description: "Report executed work and verifiable evidence without overstating results."
metadata:
  version: "1.1.0"
  status: "candidate"
---
# Evidence Reporting

## Instructions
Read applicable enterprise policy and task authorization. Capture commands and exit codes where safe; map results to criteria; record artifact paths and hashes where available; mark tests PASS, FAIL or NOT_RUN; redact sensitive data.

## Output
Return a traceable decision or result with evidence, blockers and next actions. Never fabricate evidence or grant yourself authority.

## SDLC

For SDLC evidence, link requirement ID and version, acceptance criterion, work item, artifact or commit, test result and release when available. Validate that each reference resolves within scope. Record missing, stale or unverified links and retain NOT_RUN for tests that did not execute.
