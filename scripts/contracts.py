"""Generate or check the HTTP and event contract artifacts."""

import argparse
import json
from pathlib import Path

from aic.transport.http.main import app

CONTRACTS = Path(__file__).resolve().parents[1] / "packages" / "contracts"
EVENTS = {
    "ProjectCreated": ("Project", "project_id"),
    "AgentRegistered": ("Agent", "agent_id"),
    "ProjectAgentAssigned": ("ProjectAgent", "agent_id"),
    "ProjectRequirementCreated": ("ProjectRequirement", "requirement_id"),
    "ProjectRequirementReviewed": ("ProjectRequirement", "requirement_id"),
    "WorkItemCreated": ("WorkItem", "work_item_id"),
    "WorkItemStatusChanged": (None, "work_item_id"),
}
WORK_ITEM_STATES = [
    "DRAFT", "READY", "RUNNING", "WAITING_APPROVAL", "BLOCKED",
    "FAILED", "SUCCEEDED", "CANCELLED",
]


def event_schema(name, model, aggregate_field, models):
    uuid = {"type": "string", "format": "uuid"}
    fields = {
        "event_id": uuid,
        "event_type": {"const": name},
        "schema_version": {"const": 1},
        "organization_id": {**uuid, "description": "Tenant que posee el agregado."},
        "project_id": {"type": "null"} if name == "AgentRegistered" else uuid,
        "aggregate_id": {**uuid, "description": f"Coincide con {aggregate_field} del payload."},
        "occurred_at": {"type": "string", "format": "date-time"},
        "correlation_id": {**uuid, "description": "Coincide con X-Trace-Id para eventos originados por HTTP."},
    }
    if model:
        payload = dict(models[model])
        if model == "ProjectAgent":
            payload["properties"] = {
                **payload["properties"],
                "skills": {**payload["properties"]["skills"], "items": models["SkillVersion"]},
            }
        # Campos siempre presentes en el registro persistido y emitido por el outbox.
        payload["required"] = list(payload["properties"])
    else:
        state = {"type": "string", "enum": WORK_ITEM_STATES}
        payload = {
            "type": "object",
            "additionalProperties": False,
            "required": ["work_item_id", "previous_status", "status", "version"],
            "properties": {
                "work_item_id": uuid,
                "previous_status": state,
                "status": state,
                "version": {"type": "integer", "minimum": 1},
            },
        }
    fields["payload"] = payload
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": name,
        "type": "object",
        "additionalProperties": False,
        "required": list(fields),
        "properties": fields,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    openapi = app.openapi()
    models = openapi["components"]["schemas"]
    artifacts = {CONTRACTS / "openapi.json": openapi}
    for name, (model, field) in EVENTS.items():
        artifacts[CONTRACTS / "events" / f"{name}.schema.json"] = event_schema(name, model, field, models)

    if args.check:
        from jsonschema import Draft202012Validator
        from openapi_spec_validator import validate

        validate(openapi)
        for path, document in artifacts.items():
            if path.suffixes == [".schema", ".json"]:
                Draft202012Validator.check_schema(document)
            if not path.exists() or json.loads(path.read_text(encoding="utf-8")) != document:
                raise SystemExit(f"Contrato ausente o desactualizado: {path.relative_to(CONTRACTS)}")
        return

    for path, document in artifacts.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
