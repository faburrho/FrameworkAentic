from pathlib import Path
import json, re
root = Path(__file__).resolve().parent
load = lambda f: json.loads((root / f).read_text(encoding="utf-8"))
roles = load("registry/agents.json")
shared = load("registry/shared-skills.json")
assert len(roles) == 24 and len({r["id"] for r in roles}) == len(roles)
assert len({r["role"] for r in roles}) == len(roles)
names = {s for r in roles for s in r["skills"]} | {s["name"] for s in shared}
assert len(names) == 30
for r in roles:
    assert (root / r["context"]).is_file(), r["context"]
for s in names:
    p = root / "skills" / s / "SKILL.md"
    parts = p.read_text(encoding="utf-8").split("---", 2)
    assert len(parts) == 3 and not parts[0].strip(), p
    assert re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", s) and len(s) <= 64
    assert f"name: {s}" in parts[1].splitlines(), p
    desc = next(x for x in parts[1].splitlines() if x.startswith("description: "))
    assert 0 < len(json.loads(desc[len("description: "):])) <= 1024
    assert parts[2].strip(), p
wf = load("examples/workflow.json")["tasks"]
assert len({t["id"] for t in wf}) == len(wf)
ids = {t["id"] for t in wf}
roles_by_id = {r["id"] for r in roles}
assert all(t["role_id"] in roles_by_id and set(t["depends_on"]) <= ids for t in wf)
remaining = {t["id"]: set(t["depends_on"]) for t in wf}
while remaining:
    ready = {k for k,v in remaining.items() if not v}
    assert ready, "Cyclic workflow"
    remaining = {k:v-ready for k,v in remaining.items() if k not in ready}
try:
    import jsonschema
except ImportError:
    print("Optional jsonschema not installed; contract validation skipped.")
else:
    for name in ("task-envelope", "task-result"):
        schema = load(f"contracts/{name}.schema.json")
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(load(f"examples/{name}.json"), schema)
    print("Example task contracts validated.")
print(f"PASS: {len(roles)} role contexts, {len(names)} skills, acyclic example DAG.")
