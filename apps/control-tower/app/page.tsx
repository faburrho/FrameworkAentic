import Link from "next/link";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { loginUrl } from "./login-routing";
import type { ReactNode } from "react";
import { createResource, disconnect, reviewRequirement } from "./actions";
import { collection, platform, PlatformResponseError, sessionCookie, type Agent, type CatalogRole, type Project, type ProjectAgent, type Requirement, type WorkItem } from "./platform";
import { TeamForm } from "./team-form";

export const dynamic = "force-dynamic";

const navigation = [
  { id: "overview", label: "Vista general", icon: "grid" },
  { id: "projects", label: "Proyectos", icon: "folder" },
  { id: "requirements", label: "Requisitos", icon: "list" },
  { id: "agents", label: "Agentes", icon: "agents" },
  { id: "team", label: "Equipo", icon: "agents" },
  { id: "tasks", label: "Backlog", icon: "list" },
] as const;
type View = typeof navigation[number]["id"];

const shapes = {
  grid: "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
  folder: "M3 7V5h6l2 2h10v13H3z",
  agents: "M6 8h12l2 3v8H4v-8z M12 8V4 M9 13h.01 M15 13h.01 M9 16h6",
  list: "M8 6h13 M8 12h13 M8 18h13 M3 6h.01 M3 12h.01 M3 18h.01",
  arrow: "M7 17 17 7 M7 7h10v10",
  refresh: "M20 7v5h-5 M20 12a8 8 0 1 0-2 5",
  plus: "M12 5v14 M5 12h14",
};

function Icon({ name }: { name: keyof typeof shapes }) {
  return <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round"><path d={shapes[name]} /></svg>;
}

const labels: Record<string, string> = { PLANNING: "Planificación", ACTIVE: "Activo", READY: "Lista", DRAFT: "Borrador", PENDING: "Pendiente", APPROVED: "Aprobado", REJECTED: "Rechazado" };
const notices: Record<string, string> = {
  connection: "No se pudo validar el acceso. Comprueba el token y la conexión con Platform API.",
  created: "Registro creado correctamente.",
  reviewed: "Decisión guardada.",
  "already-reviewed": "El requisito ya tiene una decisión registrada.",
  assigned: "Asignación guardada.",
  "assignment-invalid": "La API rechazó la asignación. Revisa el agente, el rol y las skills del proyecto.",
  duplicate: "Ya existe un proyecto con esa clave.",
  invalid: "La API rechazó los datos. Revisa los campos y que las dependencias pertenezcan al proyecto.",
  failed: "No se pudo confirmar la operación. Actualiza la vista antes de volver a intentarlo.",
};

function href(view: View, project?: string) {
  const query = new URLSearchParams();
  if (view !== "overview") query.set("view", view);
  if (project) query.set("project", project);
  return query.size ? `/?${query}` : "/";
}

function Status({ value }: { value: string }) {
  return <span className={`status ${value === "ACTIVE" || value === "READY" || value === "APPROVED" ? "positive" : ""}`}>{labels[value] ?? value}</span>;
}

function Panel({ title, detail, action, children }: { title: string; detail?: string; action?: ReactNode; children: ReactNode }) {
  return <section className="panel"><div className="panel-heading"><div><h2>{title}</h2>{detail && <p>{detail}</p>}</div>{action}</div>{children}</section>;
}

function ProjectList({ projects }: { projects: Project[] }) {
  return projects.length ? <div className="project-list">{projects.map((project) => (
    <Link className="project-row" href={href("requirements", project.project_id)} key={project.project_id}>
      <span className="project-icon"><Icon name="folder" /></span>
      <span className="project-main"><strong>{project.name}</strong><small>{project.key}{project.description ? ` · ${project.description}` : ""}</small></span>
      <Status value={project.status} /><Icon name="arrow" />
    </Link>
  ))}</div> : <p className="empty">Aún no hay proyectos registrados.</p>;
}

function TaskList({ tasks, agents }: { tasks: WorkItem[]; agents: Agent[] }) {
  return tasks.length ? <div className="table-wrap"><table><thead><tr><th>Tarea</th><th>Prioridad</th><th>Estado</th></tr></thead><tbody>
    {tasks.map((task) => <tr key={task.work_item_id}><td><details><summary>{task.title}</summary>
      {task.description && <p>{task.description}</p>}
      <p>ID <code>{task.work_item_id}</code></p>
      <p>Agente <strong>{agents.find((agent) => agent.agent_id === task.assigned_agent_id)?.role ?? task.assigned_agent_id ?? "Sin asignar"}</strong></p>
      <p>Criterios de aceptación</p><ul>{task.acceptance_criteria.map((criterion, index) => <li key={index}>{criterion}</li>)}</ul>
      {!!task.dependencies.length && <p>Dependencias {task.dependencies.map((id) => tasks.find((item) => item.work_item_id === id)?.title ?? id).join(", ")}</p>}
    </details></td><td><span className="priority">{task.priority}</span></td><td><Status value={task.status} /></td></tr>)}
  </tbody></table></div> : <p className="empty">Este proyecto aún no tiene tareas registradas.</p>;
}

function AgentList({ agents }: { agents: Agent[] }) {
  return agents.length ? <div className="table-wrap"><table><thead><tr><th>Rol</th><th>Especialidad</th><th>Configuración</th><th>Política</th><th>Estado</th></tr></thead><tbody>
    {agents.map((agent) => <tr key={agent.agent_id}><td><strong>{agent.role}</strong></td><td>{agent.specialty}</td><td>{agent.config_version}</td><td>{agent.model_policy}</td><td><Status value={agent.status} /></td></tr>)}
  </tbody></table></div> : <p className="empty">Aún no hay agentes registrados.</p>;
}

function TeamList({ team, agents, roles }: { team: ProjectAgent[]; agents: Agent[]; roles: CatalogRole[] }) {
  return team.length ? <div className="table-wrap"><table><thead><tr>
    <th>Agente</th><th>Rol</th><th>Skills habilitadas</th>
  </tr></thead><tbody>{team.map((member) => <tr key={member.agent_id}>
    <td><strong>{agents.find((agent) => agent.agent_id === member.agent_id)?.role ?? member.agent_id}</strong><br />Config. {member.agent_config_version}</td>
    <td>{roles.find((role) => role.role_id === member.role_id)?.title ?? member.role_id} · {member.role_version}</td>
    <td><ul className="skill-list">{member.skills.map((skill) => <li key={skill.name}>{skill.name} · {skill.version}</li>)}</ul></td>
  </tr>)}</tbody></table></div> : <p className="empty">Aún no hay agentes asignados al proyecto.</p>;
}

function ProjectPicker({ projects, project, view }: { projects: Project[]; project?: Project; view: "team" | "tasks" | "requirements" }) {
  return projects.length > 0 && <form className="project-picker" action="/">
    <input type="hidden" name="view" value={view} />
    <label>Proyecto<select name="project" defaultValue={project?.project_id}>
      {projects.map((item) => <option key={item.project_id} value={item.project_id}>{item.name}</option>)}
    </select></label>
    <button className="button secondary">Ver</button>
  </form>;
}

function RequirementList({ project, requirements }: { project: Project; requirements: Requirement[] }) {
  return requirements.length ? <div className="table-wrap"><table><thead><tr>
    <th>Requisito</th><th>Estado</th><th>Revisión</th>
  </tr></thead><tbody>{requirements.map((item) => <tr key={item.requirement_id}>
    <td><strong>{item.code} · {item.title}</strong><p>{item.description}</p></td>
    <td><Status value={item.status} /></td>
    <td>{item.status === "PENDING" ? <form action={reviewRequirement} className="top-actions">
      <input type="hidden" name="project" value={project.project_id} />
      <input type="hidden" name="requirement" value={item.requirement_id} />
      <button className="button primary" name="decision" value="APPROVED">Aprobar</button>
      <button className="button secondary" name="decision" value="REJECTED">Rechazar</button>
    </form> : <span>{item.reviewed_by}</span>}</td>
  </tr>)}</tbody></table></div> : <p className="empty">Este proyecto aún no tiene requisitos iniciales.</p>;
}

function CreateForm({ kind, project, agents = [] }: { kind: "projects" | "agents" | "tasks"; project?: Project; agents?: Agent[] }) {
  const title = kind === "projects" ? "Nuevo proyecto" : kind === "agents" ? "Registrar agente" : "Nueva tarea";
  return <details className="create"><summary className="button primary"><Icon name="plus" />{title}</summary>
    <form className="fields" action={createResource.bind(null, kind)}>
      {kind === "projects" && <>
        <label>Clave<input name="key" required maxLength={64} pattern="[A-Z0-9][A-Z0-9_\-]*" placeholder="PROYECTO" /></label>
        <label>Nombre<input name="name" required maxLength={200} /></label>
      </>}
      {kind === "agents" && <>
        <label>Rol<input name="role" required maxLength={200} /></label>
        <label>Especialidad<input name="specialty" required maxLength={200} /></label>
        <label>Versión de configuración<input name="version" required maxLength={200} placeholder="1.0.0" /></label>
        <label>Política de modelo<input name="policy" required maxLength={200} /></label>
        <label className="wide">Herramientas permitidas<textarea name="tools" placeholder="Una por línea" /></label>
      </>}
      {kind === "tasks" && <>
        <input type="hidden" name="project" value={project?.project_id} />
        <label className="wide">Título<input name="title" required maxLength={200} /></label>
        <label>Prioridad<select name="priority" defaultValue="P1">{["P0", "P1", "P2", "P3"].map((priority) => <option key={priority}>{priority}</option>)}</select></label>
        <label>Estado<select name="status"><option value="DRAFT">Borrador</option><option value="READY">Lista</option></select></label>
        <label className="wide">Agente del proyecto<select name="assigned_agent_id">
          <option value="">Sin asignar</option>
          {agents.map((agent) => <option key={agent.agent_id} value={agent.agent_id}>{agent.role} · {agent.specialty}</option>)}
        </select></label>
        <label className="wide">Criterios de aceptación<textarea name="criteria" required placeholder="Un criterio por línea" /></label>
        <label className="wide">Dependencias<textarea name="dependencies" placeholder="Un ID de tarea del mismo proyecto por línea" /></label>
      </>}
      {kind !== "agents" && <label className="wide">{kind === "projects" ? "Alcance general" : "Descripción"}
        <textarea name="description" required={kind === "projects"} maxLength={10000}
          placeholder={kind === "projects" ? "Ejemplo: app para registrar y consultar ventas." : undefined} />
      </label>}
      <button className="button primary" type="submit">Guardar</button>
    </form>
  </details>;
}

export default async function Home({ searchParams }: { searchParams: Promise<Record<string, string | string[] | undefined>> }) {
  const params = await searchParams;
  const view = navigation.find((entry) => entry.id === params.view)?.id ?? "overview";
  const destination = href(view, typeof params.project === "string" ? params.project : undefined);
  if (!(await cookies()).has(sessionCookie)) redirect(loginUrl(destination));
  const ready = platform("/health/ready").then((response) => response.ok).catch(() => false);
  let projects: Project[] = [];
  let agents: Agent[] = [];
  let tasks: WorkItem[] = [];
  let requirements: Requirement[] = [];
  let team: ProjectAgent[] = [];
  let roles: CatalogRole[] = [];
  let project: Project | undefined;
  let loadError = false;
  let projectUnavailable = false;
  try {
    [projects, agents] = await Promise.all([collection<Project>("/api/v1/projects"), collection<Agent>("/api/v1/agents")]);
    const projectRequested = typeof params.project === "string";
    const selected = projects.find((item) => item.project_id === params.project);
    projectUnavailable = projectRequested && !selected;
    project = projectUnavailable ? undefined : selected ?? projects[0];
    if (project && (view === "team" || view === "tasks")) {
      team = await collection<ProjectAgent>(`/api/v1/projects/${project.project_id}/agents`);
      if (view === "team") {
        const response = await platform("/api/v1/agent-catalog/roles");
        if (!response.ok) throw new PlatformResponseError(response.status);
        roles = await response.json();
      }
    }
    if (project && view === "requirements") {
      requirements = await collection<Requirement>(`/api/v1/projects/${project.project_id}/requirements`);
    }
    if (project && (view === "overview" || view === "tasks")) {
      tasks = await collection<WorkItem>(`/api/v1/projects/${project.project_id}/work-items`);
    }
  } catch (error) {
    if (error instanceof PlatformResponseError && error.status === 401) redirect(loginUrl(destination, "expired"));
    loadError = true;
  }
  const healthy = await ready;
  const notice = typeof params.notice === "string" && Object.hasOwn(notices, params.notice) ? notices[params.notice] : undefined;
  const current = navigation.find((entry) => entry.id === view);
  const allTasks = href("tasks", project?.project_id);

  return <div className="shell">
    <aside className="sidebar">
      <Link href="/" className="brand"><span className="brand-mark"><Icon name="agents" /></span><span>FrameworkAgentic<small>Control Tower</small></span></Link>
      <nav aria-label="Navegación principal">{navigation.map((entry) => <Link key={entry.id} href={href(entry.id, entry.id === "tasks" || entry.id === "team" || entry.id === "requirements" ? project?.project_id : undefined)} aria-current={entry.id === view ? "page" : undefined}><Icon name={entry.icon} />{entry.label}</Link>)}</nav>
      <div className="sidebar-bottom"><span className={`connection-dot ${healthy ? "online" : ""}`} /><div><strong>Platform API</strong><small>{healthy ? "Disponible" : "Sin conexión"}</small></div></div>
    </aside>
    <main className="workspace">
      <header className="topbar"><span>Control Tower <span className="slash">/</span> <strong>{current?.label}</strong></span><div className="top-actions">
        <a className="button secondary" href={href(view, project?.project_id)}><Icon name="refresh" />Actualizar</a>
        <form action={disconnect}><button className="button secondary">Cerrar sesión</button></form>
      </div></header>
      <div className="content">
        <div className="page-heading"><div><h1>{current?.label}</h1><p>{view === "overview" ? "Administra proyectos, agentes y tareas desde un solo lugar." : view === "projects" ? "Consulta y registra los proyectos de la organización." : view === "requirements" ? "Revisa los borradores generados a partir del alcance del proyecto." : view === "agents" ? "Consulta y registra agentes y sus configuraciones." : view === "team" ? "Configura los agentes, roles y skills de cada proyecto." : "Consulta tareas, estados y dependencias por proyecto."}</p></div>
          <span className={`mode ${loadError ? "" : "live"}`}>{loadError ? "Conexión interrumpida" : "Datos de la API"}</span></div>
        {notice && <p role="status" className="notice">{notice}</p>}
        {loadError ? <p role="alert" className="notice">No se pudieron cargar los datos de Platform API. Actualiza la vista para volver a intentarlo.</p> : <>
          {view === "overview" && <>
            <div className="metrics">
              <Link href={href("projects")} className="metric"><Icon name="folder" /><span>Proyectos</span><strong>{projects.length}</strong></Link>
              <Link href={href("agents")} className="metric"><Icon name="agents" /><span>Agentes activos</span><strong>{agents.filter((agent) => agent.status === "ACTIVE").length}</strong></Link>
              <Link href={allTasks} className="metric"><Icon name="list" /><span>Tareas del proyecto</span><strong>{tasks.length}</strong><small>{project?.name ?? "Sin proyecto"}</small></Link>
            </div>
            <div className="overview"><Panel title="Proyectos" action={<Link href={href("projects")} className="text-link">Ver proyectos <Icon name="arrow" /></Link>}><ProjectList projects={projects.slice(0, 5)} /></Panel>
            <Panel title="Backlog" detail={project?.name} action={<Link href={allTasks} className="text-link">Ver backlog <Icon name="arrow" /></Link>}><TaskList tasks={tasks.slice(0, 5)} agents={agents} /></Panel></div>
          </>}
          {view === "projects" && <Panel title="Proyectos registrados"><ProjectList projects={projects} /></Panel>}
          {view === "agents" && <Panel title="Agentes registrados"><AgentList agents={agents} /></Panel>}
          {view === "requirements" && <Panel title="Requisitos del proyecto" detail={project?.name}
            action={<ProjectPicker projects={projects} project={project} view="requirements" />}>
            {project ? <RequirementList project={project} requirements={requirements} /> :
              <p className="empty">{projectUnavailable ? "El proyecto solicitado no está disponible para esta sesión." : "Registra un proyecto con su alcance general."}</p>}
          </Panel>}
          {view === "team" && <>
            <Panel title="Agentes del proyecto" action={<ProjectPicker projects={projects} project={project} view="team" />}>
              {project ? <TeamList team={team} agents={agents} roles={roles} /> :
                <p className="empty">{projectUnavailable ? "El proyecto solicitado no está disponible para esta sesión." : "Registra un proyecto para asignar su equipo."}</p>}
            </Panel>
            {project && (agents.some((agent) => agent.status === "ACTIVE")
              ? <TeamForm key={project.project_id} project={project.project_id} agents={agents.filter((agent) => agent.status === "ACTIVE")} roles={roles} team={team} />
              : <p className="empty"><Link className="text-link" href={href("agents")}>Registra un agente para asignarlo.</Link></p>)}
          </>}
          {view === "tasks" && <Panel title="Tareas por proyecto" action={<ProjectPicker projects={projects} project={project} view="tasks" />}>
            {project ? <TaskList tasks={tasks} agents={agents} /> : <p className="empty">{projectUnavailable ? "El proyecto solicitado no está disponible para esta sesión." : "Registra un proyecto para administrar su backlog."}</p>}
          </Panel>}
          {(view === "projects" || view === "agents" || (view === "tasks" && project)) &&
            <CreateForm kind={view} project={project} agents={agents.filter((agent) => agent.status === "ACTIVE" && team.some((member) => member.agent_id === agent.agent_id))} />}
        </>}
      </div>
    </main>
  </div>;
}
