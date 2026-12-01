import { cookies } from "next/headers";

export const sessionCookie = "frameworkagentic-session";

export type Project = { project_id: string; key: string; name: string; description: string; status: string };
export type Agent = { agent_id: string; role: string; specialty: string; config_version: string; model_policy: string; status: string };
export type SkillVersion = { name: string; version: string };
export type CatalogRole = {
  role_id: string; title: string; version: string; default_skills: SkillVersion[]; shared_skills: SkillVersion[];
};
export type ProjectAgent = {
  agent_id: string; role_id: string; role_version: string; agent_config_version: string; skills: SkillVersion[];
};

export type Requirement = {
  requirement_id: string; agent_id: string; code: string; title: string; description: string;
  status: "PENDING" | "APPROVED" | "REJECTED"; reviewed_by: string | null; reviewed_at: string | null;
};

export type WorkItem = {
  work_item_id: string; title: string; description: string; priority: string; status: string;
  acceptance_criteria: string[]; dependencies: string[]; assigned_agent_id: string | null;
};

export async function platform(path: string, options: RequestInit = {}, token?: string) {
  const base = process.env.PLATFORM_API_URL ?? "http://localhost:8000";
  const credential = token ?? (await cookies()).get(sessionCookie)?.value;
  const headers = new Headers(options.headers);
  if (credential) headers.set("Authorization", `Bearer ${credential}`);
  return fetch(new URL(path, base), {
    ...options, headers, cache: "no-store", redirect: "error", signal: AbortSignal.timeout(4000),
  });
}

export class PlatformResponseError extends Error {
  constructor(public readonly status: number) {
    super("Platform API rejected the request");
  }
}

export async function collection<T>(path: string): Promise<T[]> {
  const results: T[] = [];
  for (let offset = 0; ; offset += 100) {
    const response = await platform(`${path}?limit=100&offset=${offset}`);
    if (!response.ok) throw new PlatformResponseError(response.status);
    const page: T[] = await response.json();
    results.push(...page);
    if (page.length < 100) return results;
  }
}
