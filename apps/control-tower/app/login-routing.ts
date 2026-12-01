const projectId = /^[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}$/i;
const views = ["projects", "requirements", "agents", "team", "tasks"];

export function safeDestination(value: unknown): string {
  if (typeof value !== "string" || !value.startsWith("/?")) return "/?view=projects";
  const input = new URLSearchParams(value.slice(2));
  const output = new URLSearchParams();
  const view = input.get("view");
  const project = input.get("project");
  if (view && views.includes(view)) output.set("view", view);
  if (project && projectId.test(project)) output.set("project", project);
  return output.size ? `/?${output}` : "/?view=projects";
}

export function loginUrl(destination: unknown, error?: "expired" | "invalid" | "unavailable"): string {
  const search = new URLSearchParams({ next: safeDestination(destination) });
  if (error) search.set("error", error);
  return `/login?${search}`;
}
