# Contratos iniciales — FrameworkAgentic

Estos son contratos de dominio orientativos para SW-01. Los nombres y formatos quedan sujetos a validación mediante OpenAPI/JSON Schema; no representan endpoints implementados.

## Project

```json
{
  "project_id": "uuid",
  "organization_id": "uuid",
  "key": "SUPER-AI-MARK",
  "name": "Super AI Mark",
  "description": "Proyecto consumidor de capacidades de FrameworkAgentic",
  "status": "PLANNING",
  "owner_id": "subject-id",
  "created_at": "RFC3339 timestamp",
  "updated_at": "RFC3339 timestamp",
  "version": 1
}
```

Estados iniciales sugeridos: `PLANNING`, `ACTIVE`, `BLOCKED`, `PAUSED`, `COMPLETED`, `ARCHIVED`.

## Agent

```json
{
  "agent_id": "uuid",
  "organization_id": "uuid",
  "role": "CODING_AGENT",
  "specialty": "frontend",
  "config_version": "1.0.0",
  "allowed_tools": ["read_repository", "edit_workspace", "run_ci_checks"],
  "model_policy": "LOCAL_FIRST_APPROVAL_REQUIRED_FOR_PAID",
  "status": "ACTIVE",
  "created_at": "RFC3339 timestamp"
}
```

El agente lógico describe capacidades y permisos. No implica desplegar un proceso LLM permanente.

## WorkItem

```json
{
  "work_item_id": "uuid",
  "organization_id": "uuid",
  "project_id": "uuid",
  "title": "Crear el primer endpoint de estado de tarea",
  "description": "Historia técnica pequeña para el vertical slice",
  "acceptance_criteria": ["..."],
  "dependencies": [],
  "priority": "P1",
  "status": "READY",
  "assigned_agent_id": null,
  "created_by": "subject-id",
  "created_at": "RFC3339 timestamp",
  "version": 1
}
```

Estados sugeridos: `DRAFT`, `READY`, `RUNNING`, `WAITING_APPROVAL`, `BLOCKED`, `FAILED`, `SUCCEEDED`, `CANCELLED`.

## CodingTask — puerto de ejecución

```json
{
  "execution_id": "uuid",
  "organization_id": "uuid",
  "project_id": "uuid",
  "work_item_id": "uuid",
  "agent_id": "uuid",
  "repository": "gitea-owner/repository",
  "base_commit": "full-commit-sha",
  "requirements": "Instrucción limitada al work item autorizado",
  "acceptance_criteria": ["..."],
  "sandbox_profile": "coding-small-v1",
  "allowed_tools": ["read_repository", "edit_workspace", "run_tests"],
  "budget_authorization_id": null,
  "timeout_seconds": 900
}
```

## CodingResult

```json
{
  "execution_id": "uuid",
  "status": "SUCCEEDED",
  "branch": "agent/work-item-id/attempt-1",
  "commit_sha": "full-commit-sha",
  "pull_request_url": "internal-gitea-url",
  "test_report_ref": "artifact-reference",
  "model_id": "provider/model-or-local-model",
  "usage": {"input_tokens": 0, "output_tokens": 0, "cost_amount": 0, "currency": "USD"},
  "incident_id": null
}
```

No informar costo como cero cuando el proveedor no entregó medición: en ese caso usar estado de conciliación `UNKNOWN`.

## DomainEvent envelope

```json
{
  "event_id": "uuid",
  "event_type": "WorkItemCreated",
  "schema_version": 1,
  "organization_id": "uuid",
  "project_id": "uuid",
  "aggregate_id": "uuid",
  "occurred_at": "RFC3339 timestamp",
  "correlation_id": "uuid",
  "payload": {}
}
```

## API error shape

Usar Problem Details (`application/problem+json`) con `type`, `title`, `status`, `detail`, `instance`, `trace_id` y errores de validación saneados. Nunca incluir secrets, prompts sensibles o stack traces internos.
