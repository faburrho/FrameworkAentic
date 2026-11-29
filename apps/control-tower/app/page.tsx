export const dynamic = "force-dynamic";

async function apiStatus(): Promise<string> {
  const apiUrl = process.env.PLATFORM_API_URL ?? "http://localhost:8000";
  try {
    const response = await fetch(new URL("/health/ready", apiUrl), {
      cache: "no-store",
      signal: AbortSignal.timeout(2000),
    });
    return response.ok ? "Disponible" : "No disponible";
  } catch {
    return "No disponible";
  }
}

export default async function Home() {
  return (
    <main>
      <h1>FrameworkAgentic</h1>
      <p>Estado de la API: {await apiStatus()}</p>
    </main>
  );
}
