"""Contratos de persistencia con consultas limitadas al tenant."""

from typing import Protocol
from uuid import UUID

from aic.domain.entities import Agent, Project, WorkItem


class ProjectRepository(Protocol):
    def get(self, organization_id: UUID, project_id: UUID) -> Project | None: ...

    def add(self, project: Project) -> None: ...


class AgentRepository(Protocol):
    def get(self, organization_id: UUID, agent_id: UUID) -> Agent | None: ...

    def add(self, agent: Agent) -> None: ...


class WorkItemRepository(Protocol):
    def get(self, organization_id: UUID, project_id: UUID, work_item_id: UUID) -> WorkItem | None: ...

    def add(self, work_item: WorkItem) -> None: ...

    def update(self, work_item: WorkItem, *, expected_version: int) -> bool:
        """Devuelve False cuando el registro falta o cambió de versión."""
        ...
