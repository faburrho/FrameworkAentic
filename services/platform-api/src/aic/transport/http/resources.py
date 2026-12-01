import json
import os
import re
from dataclasses import dataclass
from datetime import datetime
from functools import lru_cache
from secrets import compare_digest
from typing import Annotated, Literal
from uuid import UUID, uuid4, uuid5

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.encoders import jsonable_encoder
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from psycopg import errors, sql
from psycopg.types.json import Jsonb
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from aic.adapters.postgres import connect, emit, insert
from aic.transport.http.agent_catalog import roles

router = APIRouter(prefix="/api/v1")
bearer = HTTPBearer(auto_error=False, description="Token de desarrollo local")
ShortText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Description = Annotated[str, StringConstraints(max_length=10000)]


@dataclass(frozen=True)
class Identity:
    organization_id: UUID
    subject: str


@lru_cache(maxsize=1)
def development_identities() -> dict[bytes, Identity]:
    configured = os.environ.get("SW02_DEV_IDENTITIES")
    if not configured:
        token = os.environ.get("SW02_DEV_TOKEN")
        if not token:
            return {}
        return {token.encode(): Identity(UUID(os.environ["SW02_DEV_ORGANIZATION"]), "local-developer")}

    try:
        entries = json.loads(configured)
        if not isinstance(entries, list) or not entries:
            raise ValueError
        identities: dict[bytes, Identity] = {}
        for entry in entries:
            token = entry["token"]
            subject = entry["subject"]
            if not isinstance(token, str) or not re.fullmatch(r"[!-~]{16,1024}", token):
                raise ValueError
            if not isinstance(subject, str) or not subject.strip() or len(subject) > 200:
                raise ValueError
            key = token.encode()
            if key in identities:
                raise ValueError
            identities[key] = Identity(UUID(entry["organization_id"]), subject)
        return identities
    except (AttributeError, KeyError, TypeError, ValueError):
        raise RuntimeError("Invalid SW02_DEV_IDENTITIES configuration") from None


def identity(credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]) -> Identity:
    if credentials:
        candidate = credentials.credentials.encode()
        for token, caller in development_identities().items():
            if compare_digest(candidate, token):
                return caller
    raise HTTPException(401, "Token de desarrollo inválido", headers={"WWW-Authenticate": "Bearer"})

Caller = Annotated[Identity, Depends(identity)]
Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ProjectInput(Input):
    key: Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^[A-Z0-9][A-Z0-9_-]{0,63}$")]
    name: ShortText
    description: Description = ""


class ProjectCreate(ProjectInput):
    description: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=10000)]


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


class SkillVersion(Input):
    name: ShortText
    version: ShortText


class CatalogRole(Input):
    role_id: ShortText
    title: ShortText
    version: ShortText
    default_skills: list[SkillVersion]
    shared_skills: list[SkillVersion]


class ProjectAgentInput(Input):
    role_id: ShortText
    skills: list[ShortText] | None = Field(default=None, min_length=1, max_length=30)


class ProjectAgent(Input):
    organization_id: UUID
    project_id: UUID
    agent_id: UUID
    role_id: ShortText
    role_version: ShortText
    agent_config_version: ShortText
    skills: list[SkillVersion]
    updated_by: str
    updated_at: datetime


class RequirementReview(Input):
    status: Literal["APPROVED", "REJECTED"]


class ProjectRequirement(Input):
    organization_id: UUID
    project_id: UUID
    requirement_id: UUID
    agent_id: UUID
    code: str
    title: str
    description: str
    status: Literal["PENDING", "APPROVED", "REJECTED"]
    created_at: datetime
    reviewed_by: str | None
    reviewed_at: datetime | None


class WorkItemInput(Input):
    title: ShortText
    description: Description = ""
    acceptance_criteria: list[ShortText] = Field(min_length=1, max_length=100)
    dependencies: list[UUID] = Field(default_factory=list, max_length=100)
    priority: Literal["P0", "P1", "P2", "P3"] = "P1"
    status: Literal["DRAFT", "READY"] = "DRAFT"


class WorkItemCreate(WorkItemInput):
    assigned_agent_id: UUID | None = None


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


def list_rows(connection, table, id_column, scope, limit, offset, sort_column="created_at"):
    condition = sql.SQL(" AND ").join(
        sql.SQL("{} = %s").format(sql.Identifier(column)) for column in scope
    )
    return connection.execute(
        sql.SQL("SELECT * FROM {} WHERE {} ORDER BY {}, {} LIMIT %s OFFSET %s").format(
            sql.Identifier(table), condition, sql.Identifier(sort_column), sql.Identifier(id_column)
        ),
        (*scope.values(), limit, offset),
    ).fetchall()


@router.post("/projects", response_model=Project, status_code=201)
def create_project(data: ProjectCreate, caller: Caller, request: Request):
    project_id = uuid4()
    try:
        with connect() as connection:
            result = insert(connection, "projects", {
                **data.model_dump(), "project_id": project_id,
                "organization_id": caller.organization_id, "owner_id": caller.subject,
            })
            emit(connection, "ProjectCreated", caller.organization_id, project_id, project_id,
                 jsonable_encoder(result), request.state.trace_id)
            initialize_project_requirements(connection, caller, result, request.state.trace_id)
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


@router.get("/agent-catalog/roles", response_model=list[CatalogRole])
def list_catalog_roles(caller: Caller):
    return list(roles().values())


@router.get("/projects/{project_id}/agents", response_model=list[ProjectAgent])
def list_project_agents(project_id: UUID, caller: Caller, limit: Limit = 50, offset: Offset = 0):
    scope = project_scope(caller, project_id)
    with connect() as connection:
        find(connection, "projects", scope)
        return list_rows(connection, "project_agents", "agent_id", scope, limit, offset, "updated_at")


@router.put("/projects/{project_id}/agents/{agent_id}", response_model=ProjectAgent)
def assign_project_agent(project_id: UUID, agent_id: UUID, data: ProjectAgentInput, caller: Caller, request: Request):
    scope = project_scope(caller, project_id)
    with connect() as connection:
        find(connection, "projects", scope)
        agent = find(connection, "agents", {"organization_id": caller.organization_id, "agent_id": agent_id})
        if agent["status"] != "ACTIVE":
            raise HTTPException(422, "El agente debe estar activo")
        role = roles().get(data.role_id)
        if role is None:
            raise HTTPException(422, "El rol no existe en el catálogo")
        available = {skill["name"]: skill for skill in role["default_skills"] + role["shared_skills"]}
        selected = data.skills if data.skills is not None else [skill["name"] for skill in role["default_skills"]]
        if len(set(selected)) != len(selected) or any(name not in available for name in selected):
            raise HTTPException(422, "Las skills deben ser únicas y estar habilitadas para el rol")
        skills = [available[name] for name in sorted(selected)]
        return save_project_agent(connection, caller, project_id, agent, role, skills, request.state.trace_id)


def save_project_agent(connection, caller, project_id, agent, role, skills, trace_id):
    scope = project_scope(caller, project_id)
    agent_id = agent["agent_id"]
    result = connection.execute(
        """
        INSERT INTO project_agents
            (organization_id, project_id, agent_id, role_id, role_version, agent_config_version, skills, updated_by)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (organization_id, project_id, agent_id) DO UPDATE
            SET role_id = EXCLUDED.role_id, role_version = EXCLUDED.role_version,
                agent_config_version = EXCLUDED.agent_config_version, skills = EXCLUDED.skills,
                updated_by = EXCLUDED.updated_by, updated_at = now()
            WHERE (project_agents.role_id, project_agents.role_version, project_agents.agent_config_version,
                project_agents.skills) IS DISTINCT FROM
                (EXCLUDED.role_id, EXCLUDED.role_version, EXCLUDED.agent_config_version, EXCLUDED.skills)
        RETURNING *
        """,
        (caller.organization_id, project_id, agent_id, role["role_id"], role["version"],
         agent["config_version"], Jsonb(skills), caller.subject),
    ).fetchone()
    if result is None:
        return find(connection, "project_agents", {**scope, "agent_id": agent_id})
    emit(connection, "ProjectAgentAssigned", caller.organization_id, project_id, agent_id,
         jsonable_encoder(result), trace_id)
    return result


def initialize_project_requirements(connection, caller, project, trace_id):
    role = roles()["AIC-AG-005"]
    skill = next(item for item in role["default_skills"] if item["name"] == "requirements-analysis")
    project_id = project["project_id"]
    agent_id = uuid5(caller.organization_id, "frameworkagentic:default:business-analyst")
    agent = connection.execute(
        """
        INSERT INTO agents
            (organization_id, agent_id, role, specialty, config_version, allowed_tools, model_policy)
        VALUES (%s, %s, %s, %s, %s, ARRAY[]::text[], 'LOCAL_ONLY')
        ON CONFLICT (organization_id, agent_id) DO NOTHING
        RETURNING *
        """,
        (caller.organization_id, agent_id, "business-analyst", "requirements-analysis", role["version"]),
    ).fetchone()
    if agent is None:
        agent = find(connection, "agents", {"organization_id": caller.organization_id, "agent_id": agent_id})
    else:
        emit(connection, "AgentRegistered", caller.organization_id, None, agent_id,
             jsonable_encoder(agent), trace_id)
    if agent["status"] != "ACTIVE":
        raise HTTPException(422, "El analista predeterminado debe estar activo")
    save_project_agent(connection, caller, project_id, agent, role, [skill], trace_id)

    drafts = (
        ("REQ-01", "Alcance inicial", project["description"]),
        ("REQ-02", "Usuarios y responsabilidades",
         "Identificar quién usará la solución y qué acciones debe poder realizar cada perfil."),
        ("REQ-03", "Flujo principal",
         "Definir el flujo principal del alcance, sus entradas, el resultado esperado y las excepciones."),
        ("REQ-04", "Criterios de aceptación",
         "Acordar cómo se comprobará el flujo principal y qué condiciones debe cumplir la primera entrega."),
    )
    if re.search(r"\bventas?\b", project["description"], flags=re.IGNORECASE):
        drafts += (
            ("REQ-05", "Registrar una venta",
             "Propuesta por validar: registrar artículos, cantidades y el total de una venta."),
            ("REQ-06", "Consultar ventas registradas",
             "Propuesta por validar: consultar ventas por fecha y abrir el detalle de una venta registrada."),
        )
    for code, title, description in drafts:
        requirement_id = uuid4()
        requirement = insert(connection, "project_requirements", {
            **project_scope(caller, project_id), "requirement_id": requirement_id, "agent_id": agent_id,
            "code": code, "title": title, "description": description,
        })
        emit(connection, "ProjectRequirementCreated", caller.organization_id, project_id, requirement_id,
             jsonable_encoder(requirement), trace_id)


@router.get("/projects/{project_id}/requirements", response_model=list[ProjectRequirement])
def list_project_requirements(project_id: UUID, caller: Caller, limit: Limit = 50, offset: Offset = 0):
    scope = project_scope(caller, project_id)
    with connect() as connection:
        find(connection, "projects", scope)
        return list_rows(connection, "project_requirements", "requirement_id", scope, limit, offset, "code")


@router.put("/projects/{project_id}/requirements/{requirement_id}/review", response_model=ProjectRequirement)
def review_project_requirement(
    project_id: UUID, requirement_id: UUID, data: RequirementReview, caller: Caller, request: Request,
):
    scope = {**project_scope(caller, project_id), "requirement_id": requirement_id}
    with connect() as connection:
        result = connection.execute(
            """
            UPDATE project_requirements SET status = %s, reviewed_by = %s, reviewed_at = now()
            WHERE organization_id = %s AND project_id = %s AND requirement_id = %s AND status = 'PENDING'
            RETURNING *
            """,
            (data.status, caller.subject, caller.organization_id, project_id, requirement_id),
        ).fetchone()
        if result is None:
            existing = find(connection, "project_requirements", scope)
            if existing["status"] == data.status:
                return existing
            raise HTTPException(409, "El requisito ya tiene una decisión registrada")
        emit(connection, "ProjectRequirementReviewed", caller.organization_id, project_id, requirement_id,
             jsonable_encoder(result), request.state.trace_id)
        return result


@router.post("/projects/{project_id}/work-items", response_model=WorkItem, status_code=201)
def create_work_item(project_id: UUID, data: WorkItemCreate, caller: Caller, request: Request):
    scope = project_scope(caller, project_id)
    work_item_id = uuid4()
    with connect() as connection:
        find(connection, "projects", scope)
        if data.assigned_agent_id is not None:
            assigned = connection.execute(
                """
                SELECT 1 FROM project_agents AS pa JOIN agents AS a USING (organization_id, agent_id)
                WHERE pa.organization_id = %s AND pa.project_id = %s AND pa.agent_id = %s
                AND a.status = 'ACTIVE'
                """,
                (caller.organization_id, project_id, data.assigned_agent_id),
            ).fetchone()
            if assigned is None:
                raise HTTPException(422, "El agente debe estar activo y asignado a este proyecto")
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
