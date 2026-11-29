import os
from dataclasses import dataclass
from datetime import datetime
from secrets import compare_digest
from typing import Annotated, Literal
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.encoders import jsonable_encoder
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from psycopg import errors, sql
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from aic.adapters.postgres import connect, emit, insert

router = APIRouter(prefix="/api/v1")
bearer = HTTPBearer(auto_error=False, description="Token de desarrollo local")
ShortText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Description = Annotated[str, StringConstraints(max_length=10000)]


@dataclass(frozen=True)
class Identity:
    organization_id: UUID
    subject: str


def identity(credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]) -> Identity:
    token = os.environ.get("SW02_DEV_TOKEN")
    if not token or not credentials or not compare_digest(credentials.credentials.encode(), token.encode()):
        raise HTTPException(401, "Token de desarrollo inválido", headers={"WWW-Authenticate": "Bearer"})
    return Identity(UUID(os.environ["SW02_DEV_ORGANIZATION"]), "local-developer")


Caller = Annotated[Identity, Depends(identity)]
Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ProjectInput(Input):
    key: Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^[A-Z0-9][A-Z0-9_-]{0,63}$")]
    name: ShortText
    description: Description = ""


class Project(ProjectInput):
    organization_id: UUID
    project_id: UUID
    status: Literal["PLANNING"]
    owner_id: str
    created_at: datetime
    updated_at: datetime
    version: int


class AgentInput(Input):
    role: ShortText
    specialty: ShortText
    config_version: ShortText
    allowed_tools: list[ShortText] = Field(default_factory=list, max_length=100)
    model_policy: ShortText


class Agent(AgentInput):
    organization_id: UUID
    agent_id: UUID
    status: Literal["ACTIVE"]
    created_at: datetime


class WorkItemInput(Input):
    title: ShortText
    description: Description = ""
    acceptance_criteria: list[ShortText] = Field(min_length=1, max_length=100)
    dependencies: list[UUID] = Field(default_factory=list, max_length=100)
    priority: Literal["P0", "P1", "P2", "P3"] = "P1"
    status: Literal["DRAFT", "READY"] = "DRAFT"


class WorkItem(WorkItemInput):
    organization_id: UUID
    project_id: UUID
    work_item_id: UUID
    assigned_agent_id: UUID | None
    created_by: str
    created_at: datetime
    version: int


def find(connection, table, scope):
    condition = sql.SQL(" AND ").join(
        sql.SQL("{} = %s").format(sql.Identifier(column)) for column in scope
    )
    result = connection.execute(
        sql.SQL("SELECT * FROM {} WHERE {}").format(sql.Identifier(table), condition),
        tuple(scope.values()),
    ).fetchone()
    if result is None:
        raise HTTPException(404, "Recurso no encontrado")
    return result


def list_rows(connection, table, id_column, scope, limit, offset):
    condition = sql.SQL(" AND ").join(
        sql.SQL("{} = %s").format(sql.Identifier(column)) for column in scope
    )
    return connection.execute(
        sql.SQL("SELECT * FROM {} WHERE {} ORDER BY created_at, {} LIMIT %s OFFSET %s").format(
            sql.Identifier(table), condition, sql.Identifier(id_column)
        ),
        (*scope.values(), limit, offset),
    ).fetchall()


@router.post("/projects", response_model=Project, status_code=201)
def create_project(data: ProjectInput, caller: Caller, request: Request):
    project_id = uuid4()
    try:
        with connect() as connection:
            result = insert(connection, "projects", {
                **data.model_dump(), "project_id": project_id,
                "organization_id": caller.organization_id, "owner_id": caller.subject,
            })
            emit(connection, "ProjectCreated", caller.organization_id, project_id, project_id,
                 jsonable_encoder(result), request.state.trace_id)
            return result
    except errors.UniqueViolation as exc:
        raise HTTPException(409, "La clave del proyecto ya existe") from exc


@router.get("/projects", response_model=list[Project])
def list_projects(caller: Caller, limit: Limit = 50, offset: Offset = 0):
    with connect() as connection:
        return list_rows(connection, "projects", "project_id", {
            "organization_id": caller.organization_id,
        }, limit, offset)


@router.get("/projects/{project_id}", response_model=Project)
def get_project(project_id: UUID, caller: Caller):
    with connect() as connection:
        return find(connection, "projects", {
            "organization_id": caller.organization_id, "project_id": project_id,
        })


@router.post("/agents", response_model=Agent, status_code=201)
def create_agent(data: AgentInput, caller: Caller, request: Request):
    agent_id = uuid4()
    with connect() as connection:
        result = insert(connection, "agents", {
            **data.model_dump(), "agent_id": agent_id, "organization_id": caller.organization_id,
        })
        emit(connection, "AgentRegistered", caller.organization_id, None, agent_id,
             jsonable_encoder(result), request.state.trace_id)
        return result


@router.get("/agents", response_model=list[Agent])
def list_agents(caller: Caller, limit: Limit = 50, offset: Offset = 0):
    with connect() as connection:
        return list_rows(connection, "agents", "agent_id", {
            "organization_id": caller.organization_id,
        }, limit, offset)


@router.get("/agents/{agent_id}", response_model=Agent)
def get_agent(agent_id: UUID, caller: Caller):
    with connect() as connection:
        return find(connection, "agents", {
            "organization_id": caller.organization_id, "agent_id": agent_id,
        })


def project_scope(caller, project_id):
    return {"organization_id": caller.organization_id, "project_id": project_id}


@router.post("/projects/{project_id}/work-items", response_model=WorkItem, status_code=201)
def create_work_item(project_id: UUID, data: WorkItemInput, caller: Caller, request: Request):
    scope = project_scope(caller, project_id)
    work_item_id = uuid4()
    with connect() as connection:
        find(connection, "projects", scope)
        dependencies = set(data.dependencies)
        if len(dependencies) != len(data.dependencies):
            raise HTTPException(422, "Las dependencias deben ser únicas")
        if dependencies:
            found = connection.execute(
                "SELECT count(*) AS total FROM work_items "
                "WHERE organization_id = %s AND project_id = %s AND work_item_id = ANY(%s)",
                (caller.organization_id, project_id, data.dependencies),
            ).fetchone()
            if found["total"] != len(dependencies):
                raise HTTPException(422, "Cada dependencia debe existir en el mismo proyecto")
        result = insert(connection, "work_items", {
            **data.model_dump(), **scope, "work_item_id": work_item_id, "created_by": caller.subject,
        })
        emit(connection, "WorkItemCreated", caller.organization_id, project_id, work_item_id,
             jsonable_encoder(result), request.state.trace_id)
        return result


@router.get("/projects/{project_id}/work-items", response_model=list[WorkItem])
def list_work_items(project_id: UUID, caller: Caller, limit: Limit = 50, offset: Offset = 0):
    scope = project_scope(caller, project_id)
    with connect() as connection:
        find(connection, "projects", scope)
        return list_rows(connection, "work_items", "work_item_id", scope, limit, offset)


@router.get("/projects/{project_id}/work-items/{work_item_id}", response_model=WorkItem)
def get_work_item(project_id: UUID, work_item_id: UUID, caller: Caller):
    with connect() as connection:
        return find(connection, "work_items", {
            **project_scope(caller, project_id), "work_item_id": work_item_id,
        })
