"use server";

import { cookies, headers } from "next/headers";
import { redirect } from "next/navigation";
import { loginUrl, safeDestination } from "./login-routing";
import { platform, sessionCookie } from "./platform";

function value(form: FormData, key: string) {
  return String(form.get(key) ?? "").trim();
}

const uuid = /^[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}$/i;

function lines(form: FormData, key: string) {
  return value(form, key).split(/\r?\n/).map((line) => line.trim()).filter(Boolean);
}

export async function connect(form: FormData) {
  const destination = safeDestination(form.get("next"));
  const token = value(form, "token");
  if (!token || token.length > 1024 || !/^[!-~]+$/.test(token)) redirect(loginUrl(destination, "invalid"));
  const response = await platform("/api/v1/projects?limit=1", {}, token).catch(() => null);
  if (response?.status === 401 || response?.status === 403) redirect(loginUrl(destination, "invalid"));
  if (!response?.ok) redirect(loginUrl(destination, "unavailable"));
  const requestHeaders = await headers();
  (await cookies()).set(sessionCookie, token, {
    httpOnly: true, sameSite: "strict", path: "/", maxAge: 3600,
    secure: requestHeaders.get("x-forwarded-proto") === "https",
  });
  redirect(destination);
}

export async function disconnect() {
  (await cookies()).delete(sessionCookie);
  redirect("/login");
}

export async function createResource(kind: "projects" | "agents" | "tasks", form: FormData) {
  const project = value(form, "project");
  const target = new URLSearchParams({ view: kind });
  const validProject = uuid.test(project);
  if (kind === "tasks" && validProject) target.set("project", project);

  let status: number | undefined;
  if ((await cookies()).has(sessionCookie) && (kind === "projects" || kind === "agents" || (kind === "tasks" && validProject))) {
    const body = kind === "projects"
      ? { key: value(form, "key"), name: value(form, "name"), description: value(form, "description") }
      : kind === "agents"
        ? { role: value(form, "role"), specialty: value(form, "specialty"), config_version: value(form, "version"),
            model_policy: value(form, "policy"), allowed_tools: lines(form, "tools") }
        : { title: value(form, "title"), description: value(form, "description"), priority: value(form, "priority"),
            status: value(form, "status"), acceptance_criteria: lines(form, "criteria"), dependencies: lines(form, "dependencies"),
            assigned_agent_id: value(form, "assigned_agent_id") || null };
    const path = kind === "tasks" ? `projects/${project}/work-items` : kind;
    const response = await platform(`/api/v1/${path}`, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
    }).catch(() => null);
    status = response?.status;
    if (kind === "projects" && response?.status === 201) {
      const created = await response.json();
      if (typeof created.project_id === "string" && uuid.test(created.project_id)) {
        redirect(`/?view=requirements&project=${created.project_id}&notice=created`);
      }
    }
  }
  target.set("notice", status === 201 ? "created" : status === 409 ? "duplicate" :
    status === 422 ? "invalid" : status === 401 ? "connection" : "failed");
  redirect(`/?${target}`);
}

export async function assignProjectAgent(form: FormData) {
  const project = value(form, "project");
  const agent = value(form, "agent");
  const target = new URLSearchParams({ view: "team" });
  if (uuid.test(project)) target.set("project", project);
  let status: number | undefined;
  if (uuid.test(project) && uuid.test(agent) && (await cookies()).has(sessionCookie)) {
    const response = await platform(`/api/v1/projects/${project}/agents/${agent}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ role_id: value(form, "role"), skills: form.getAll("skills").map(String) }),
    }).catch(() => null);
    status = response?.status;
  }
  target.set("notice", status === 200 ? "assigned" : status === 401 ? "connection" : status === 422 || status === 404 ? "assignment-invalid" : "failed");
  redirect(`/?${target}`);
}

export async function reviewRequirement(form: FormData) {
  const project = value(form, "project");
  const requirement = value(form, "requirement");
  const decision = value(form, "decision");
  const target = new URLSearchParams({ view: "requirements" });
  if (uuid.test(project)) target.set("project", project);
  let status: number | undefined;
  if (uuid.test(project) && uuid.test(requirement) && (decision === "APPROVED" || decision === "REJECTED")) {
    const response = await platform(`/api/v1/projects/${project}/requirements/${requirement}/review`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status: decision }),
    }).catch(() => null);
    status = response?.status;
  }
  if (status === 401) redirect(loginUrl(`/?${target}`, "expired"));
  target.set("notice", status === 200 ? "reviewed" : status === 409 ? "already-reviewed" : "failed");
  redirect(`/?${target}`);
}
