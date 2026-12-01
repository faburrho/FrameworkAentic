# AitomationCore Enterprise AI Software Factory v1.0

A design and context/skill starter kit, not a deployed agent runtime. Includes 24 role contexts, 24 role-specific skills and six cross-cutting skills. Each is a draft pending project certification. No credentials, cloud calls, dependencies installed or production changes are included.

## Structure
- `AGENTS.md`: common entry point.
- `policy/enterprise-policy.md`: inherited governance.
- `agents/*/CONTEXT.md`: role identity, professional expertise, responsibilities, deliverables, boundaries and indicators.
- `skills/*/SKILL.md`: portable Agent Skills convention (name, description, body, optional metadata).
- `registry/`: machine-readable role catalog, shared skills and unconfigured model tiers.
- `contracts/`: JSON Schema task/result envelopes.
- `examples/`: illustrative ShoppingStore task DAG and envelopes. Example authorizations are not real.
- `validate.py`: offline structural check.

## Integration
1. Extract into a version-controlled staging directory, e.g. `agent-factory/`. Review role and policy changes before merge. Do not overwrite existing repository instructions blindly.
2. Run `python validate.py`. With the optional `jsonschema` package already installed, it also validates the example contracts.
3. Configure your orchestrator to load the common policy, one role context, task envelope and relevant skills. Send only needed approved project/tenant context. Reject any missing authorization or budget. Keep role context separate from client-specific skill discovery.
4. Register each skill through the selected client's supported mechanism (for example repository skill discovery directories or explicit SDK registration). Consult the installed version's documentation before copying; the root `skills/` directory in this package is a neutral source, not an automatic installation for all clients. Use `AGENTS.md` as a reference; adapt it to client conventions as required.
5. Map capability profiles to actual authorized model IDs and rates; wire tool allowlists, PostgreSQL workflow/budget/outbox, MongoDB historical metadata, Gitea artifact provenance and Qdrant indexing. Implement runtime policies, access controls, scheduling and independent gates before allowing autonomous execution. OpenHands, Claude Code and Codex are candidate workers, not the governance authority.
6. Start with one isolated pilot using the example DAG, zero-cost tools and no production permissions. Add expansion roles after the MVP demonstrates reliable state recovery, budget enforcement, isolation and independent validation.

## Context assembly
`shared policy + assigned role + approved project context + task envelope + relevant skills + authorized evidence`. Load full skill instructions only when relevant. The role is the professional identity; a skill is a reusable procedure; an engine/model executes it. Multiple worker instances may use the same profile, provided isolation and separation of duties are enforced.

## Design decisions and limitations
The 24-role split, six common skills, MVP/expansion tags and 60-second scheduler fallback are proposed defaults, not user-approved changes. The existing 300k daily cap, Zero Cost First, human daily approval for billable tasks and two-attempt DevSecOps escalation are preserved. Actual tool policies, model availability/prices, schema integration and platform-specific discovery have not been tested. No agents are running. Production approval is intentionally human-controlled in this baseline.

## Format references
- https://agentskills.io/specification
- https://github.com/agentskills/agentskills
- https://github.com/OpenHands/extensions/tree/main/skills
