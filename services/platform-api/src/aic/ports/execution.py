"""Contratos de orquestación, modelos, auditoría y ejecución de código."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Protocol
from uuid import UUID


@dataclass(frozen=True, slots=True, kw_only=True)
class ExecutionContext:
    organization_id: UUID
    project_id: UUID
    work_item_id: UUID
    execution_id: UUID
    correlation_id: UUID


class WorkflowPort(Protocol):
    def dispatch(self, context: ExecutionContext, *, idempotency_key: str) -> None:
        """Despacha el workflow una sola vez por clave dentro del tenant."""
        ...


@dataclass(frozen=True, slots=True, kw_only=True)
class ModelRequest:
    context: ExecutionContext
    agent_id: UUID
    model_policy: str
    prompt: str
    budget_authorization_id: UUID | None = None


@dataclass(frozen=True, slots=True, kw_only=True)
class ModelResult:
    model_id: str
    content: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    cost_amount: Decimal | None = None
    currency: str | None = None


class ModelGatewayPort(Protocol):
    def complete(self, request: ModelRequest) -> ModelResult:
        """Respeta la política de modelo y exige autorización para consumo facturable."""
        ...


@dataclass(frozen=True, slots=True, kw_only=True)
class AuditRecord:
    event_id: UUID
    organization_id: UUID
    correlation_id: UUID
    occurred_at: datetime
    actor_id: str
    action: str
    project_id: UUID | None = None
    execution_id: UUID | None = None


class AuditPort(Protocol):
    def append(self, record: AuditRecord) -> None: ...


@dataclass(frozen=True, slots=True, kw_only=True)
class CodingTask:
    context: ExecutionContext
    agent_id: UUID
    repository: str
    base_commit: str
    requirements: str
    acceptance_criteria: tuple[str, ...]
    sandbox_profile: str
    allowed_tools: tuple[str, ...]
    timeout_seconds: int
    budget_authorization_id: UUID | None = None


@dataclass(frozen=True, slots=True, kw_only=True)
class CodingResult:
    execution_id: UUID
    status: str
    branch: str | None = None
    commit_sha: str | None = None
    pull_request_url: str | None = None
    test_report_ref: str | None = None
    model_id: str | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None
    cost_amount: Decimal | None = None
    currency: str | None = None
    incident_id: UUID | None = None


class CodingAgentPort(Protocol):
    def run(self, task: CodingTask) -> CodingResult:
        """Ejecuta la tarea dentro del perfil y las herramientas autorizadas."""
        ...
