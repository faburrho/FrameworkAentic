"""Entidades de dominio de la plataforma."""

import re
from dataclasses import dataclass, replace
from datetime import datetime
from enum import StrEnum
from uuid import UUID


class ProjectStatus(StrEnum):
    PLANNING = "PLANNING"
    ACTIVE = "ACTIVE"
    BLOCKED = "BLOCKED"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    ARCHIVED = "ARCHIVED"


class AgentStatus(StrEnum):
    ACTIVE = "ACTIVE"


class WorkItemStatus(StrEnum):
    DRAFT = "DRAFT"
    READY = "READY"
    RUNNING = "RUNNING"
    WAITING_APPROVAL = "WAITING_APPROVAL"
    BLOCKED = "BLOCKED"
    FAILED = "FAILED"
    SUCCEEDED = "SUCCEEDED"
    CANCELLED = "CANCELLED"


class Priority(StrEnum):
    P0 = "P0"
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"


def _validate_text(field: str, value: str, maximum: int = 200) -> None:
    if not value.strip() or len(value) > maximum:
        raise ValueError(f"{field} requiere texto no vacío de hasta {maximum} caracteres")


def _validate_timestamp(field: str, value: datetime) -> None:
    if value.utcoffset() is None:
        raise ValueError(f"{field} requiere zona horaria")


@dataclass(frozen=True, slots=True, kw_only=True)
class Project:
    organization_id: UUID
    project_id: UUID
    key: str
    name: str
    owner_id: str
    created_at: datetime
    updated_at: datetime
    description: str = ""
    status: ProjectStatus = ProjectStatus.PLANNING
    version: int = 1

    def __post_init__(self) -> None:
        if re.fullmatch(r"[A-Z0-9][A-Z0-9_-]{0,63}", self.key) is None:
            raise ValueError("key debe cumplir el formato de clave de proyecto")
        _validate_text("name", self.name)
        _validate_timestamp("created_at", self.created_at)
        _validate_timestamp("updated_at", self.updated_at)
        if not self.owner_id.strip():
            raise ValueError("owner_id es obligatorio")
        if len(self.description) > 10000:
            raise ValueError("description admite hasta 10000 caracteres")
        if self.updated_at < self.created_at:
            raise ValueError("updated_at debe ser igual o posterior a created_at")
        if self.version < 1:
            raise ValueError("version debe ser positiva")
        object.__setattr__(self, "status", ProjectStatus(self.status))


@dataclass(frozen=True, slots=True, kw_only=True)
class Agent:
    organization_id: UUID
    agent_id: UUID
    role: str
    specialty: str
    config_version: str
    model_policy: str
    created_at: datetime
    allowed_tools: tuple[str, ...] = ()
    status: AgentStatus = AgentStatus.ACTIVE

    def __post_init__(self) -> None:
        _validate_text("role", self.role)
        _validate_text("specialty", self.specialty)
        _validate_text("config_version", self.config_version)
        _validate_text("model_policy", self.model_policy)
        _validate_timestamp("created_at", self.created_at)
        if len(self.allowed_tools) > 100:
            raise ValueError("allowed_tools admite hasta 100 herramientas")
        for tool in self.allowed_tools:
            _validate_text("allowed_tools", tool)
        object.__setattr__(self, "allowed_tools", tuple(self.allowed_tools))
        object.__setattr__(self, "status", AgentStatus(self.status))


@dataclass(frozen=True, slots=True, kw_only=True)
class WorkItem:
    organization_id: UUID
    project_id: UUID
    work_item_id: UUID
    title: str
    acceptance_criteria: tuple[str, ...]
    created_by: str
    created_at: datetime
    description: str = ""
    dependencies: tuple[UUID, ...] = ()
    priority: Priority = Priority.P1
    status: WorkItemStatus = WorkItemStatus.DRAFT
    assigned_agent_id: UUID | None = None
    version: int = 1

    def __post_init__(self) -> None:
        _validate_text("title", self.title)
        _validate_timestamp("created_at", self.created_at)
        if not self.created_by.strip():
            raise ValueError("created_by es obligatorio")
        if len(self.description) > 10000:
            raise ValueError("description admite hasta 10000 caracteres")
        if not 1 <= len(self.acceptance_criteria) <= 100:
            raise ValueError("acceptance_criteria requiere entre 1 y 100 criterios")
        for criterion in self.acceptance_criteria:
            _validate_text("acceptance_criteria", criterion)
        if len(self.dependencies) > 100 or len(set(self.dependencies)) != len(self.dependencies):
            raise ValueError("dependencies admite hasta 100 identificadores únicos")
        if self.work_item_id in self.dependencies:
            raise ValueError("dependencies no puede incluir la propia tarea")
        if self.version < 1:
            raise ValueError("version debe ser positiva")
        object.__setattr__(self, "acceptance_criteria", tuple(self.acceptance_criteria))
        object.__setattr__(self, "dependencies", tuple(self.dependencies))
        object.__setattr__(self, "priority", Priority(self.priority))
        object.__setattr__(self, "status", WorkItemStatus(self.status))

    def assign_to(self, agent: Agent) -> "WorkItem":
        """Comprueba el tenant y devuelve una nueva versión cuando cambia la asignación."""
        if agent.organization_id != self.organization_id:
            raise ValueError("El agente debe pertenecer a la misma organización")
        if self.assigned_agent_id == agent.agent_id:
            return self
        return replace(self, assigned_agent_id=agent.agent_id, version=self.version + 1)

    def validate_dependency_scope(self, dependency: "WorkItem") -> None:
        """Comprueba el ámbito de una dependencia cargada por el caso de uso."""
        if (self.organization_id, self.project_id) != (dependency.organization_id, dependency.project_id):
            raise ValueError("La dependencia debe pertenecer a la misma organización y proyecto")
