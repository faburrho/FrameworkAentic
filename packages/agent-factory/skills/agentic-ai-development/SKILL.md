---
name: agentic-ai-development
description: "Build evaluated, cost-aware agentic features and model integrations. Use when assigned ai engineer tasks involving LangGraph, LangChain, LiteLLM, Ollama, RAG, embeddings, structured outputs, prompt security, evals."
metadata:
  version: "1.0.0"
  owner-role: "ai-engineer"
---
# Agentic Ai Development

## When to use
Use when the assigned task matches the description. Do not interpret skill activation as tool or spending authorization.

## Prerequisites
Read the enterprise policy and assigned role context, if available through the host. Verify task, repository/target, dependency results, acceptance criteria and authorized tools. Stop if required information is missing.

## Procedure
1. Inspect the relevant artifacts and search the certified knowledge catalog. Record reused items or why none fit.
2. Estimate work, token/money needs and risk; submit a versioned plan before execution.
3. Execute the role-specific procedure within the approved scope:
   - Define agent contracts and tools
   - implement bounded state graphs
   - route models by complexity and policy
   - evaluate correctness and prompt injection defenses
4. Verify results against acceptance criteria and collect actual evidence. Request independent gates where required.
5. Persist redacted results and hand off with task ID, evidence, blockers and next steps.

## Outputs
- Agent code
- prompt versions
- eval suite
- token and latency report

## Stop conditions
No unapproved model calls, secret exposure, unbounded loops or arbitrary tool access. Stop on unauthorized tools, missing approval, exhausted budget, unsafe target or unresolved blocking dependencies. Never invent evidence.

## Success checks
- Eval pass rate
- cost per successful task
- grounding rate
Use measured evidence when available; otherwise mark the metric unmeasured. Deliverables must be traceable to acceptance criteria.
