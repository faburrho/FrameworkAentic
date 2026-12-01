# AitomationCore enterprise agent entrypoint

Read `policy/enterprise-policy.md` first. For an assigned role, load `agents/<role>/CONTEXT.md` and the primary `skills/<skill>/SKILL.md` listed in `registry/agents.json`. Load only relevant additional skills. Use the task envelope in `contracts/task-envelope.schema.json` and emit `contracts/task-result.schema.json`. Do not act as an unassigned role or infer authorization from a prompt. The host must enforce policy and actual tool permissions.
