"use client";

import { useState } from "react";
import { assignProjectAgent } from "./actions";
import type { Agent, CatalogRole, ProjectAgent } from "./platform";

export function TeamForm({ project, agents, roles, team }: {
  project: string;
  agents: Agent[];
  roles: CatalogRole[];
  team: ProjectAgent[];
}) {
  const [agentId, setAgentId] = useState("");
  const [roleId, setRoleId] = useState("");
  const [skills, setSkills] = useState<string[]>([]);
  const role = roles.find((item) => item.role_id === roleId);
  const available = [...(role?.default_skills ?? []), ...(role?.shared_skills ?? [])];

  function selectAgent(id: string) {
    const current = team.find((entry) => entry.agent_id === id);
    setAgentId(id);
    setRoleId(current?.role_id ?? "");
    setSkills(current?.skills.map((skill) => skill.name) ?? []);
  }

  function selectRole(id: string) {
    setRoleId(id);
    setSkills(roles.find((item) => item.role_id === id)?.default_skills.map((skill) => skill.name) ?? []);
  }

  return <details className="create">
    <summary className="button primary">Asignar agente</summary>
    <form className="fields" action={assignProjectAgent}>
      <input type="hidden" name="project" value={project} />
      <label>Agente<select name="agent" required value={agentId} onChange={(event) => selectAgent(event.target.value)}>
        <option value="">Seleccionar agente</option>
        {agents.map((agent) => <option value={agent.agent_id} key={agent.agent_id}>{agent.role} · {agent.specialty}</option>)}
      </select></label>
      <label>Rol del proyecto<select name="role" required value={roleId} onChange={(event) => selectRole(event.target.value)}>
        <option value="">Seleccionar rol</option>
        {roles.map((item) => <option value={item.role_id} key={item.role_id}>{item.title} · {item.version}</option>)}
      </select></label>
      {role && <fieldset className="wide skill-options">
        <legend>Skills habilitadas</legend>
        {available.map((skill) => <label key={skill.name}>
          <input type="checkbox" name="skills" value={skill.name} checked={skills.includes(skill.name)}
            onChange={(event) => setSkills(event.target.checked ? [...skills, skill.name] : skills.filter((name) => name !== skill.name))} />
          {skill.name} · {skill.version}
        </label>)}
      </fieldset>}
      <button className="button primary" disabled={!agentId || !role || !available.some((skill) => skills.includes(skill.name))}>Guardar asignación</button>
    </form>
  </details>;
}
