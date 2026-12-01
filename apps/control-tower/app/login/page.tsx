import type { Metadata } from "next";
import { safeDestination } from "../login-routing";
import { LoginForm } from "./form";
import styles from "./login.module.css";

export const metadata: Metadata = { title: "Iniciar sesión | FrameworkAgentic" };

const messages = {
  invalid: "La credencial no es válida. Comprueba el token de tu organización.",
  unavailable: "Platform API no está disponible en este momento. Vuelve a intentarlo.",
  expired: "Tu sesión venció o perdió el acceso. Inicia sesión para continuar.",
};

export default async function LoginPage({ searchParams }: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const params = await searchParams;
  const message = typeof params.error === "string" && Object.hasOwn(messages, params.error)
    ? messages[params.error as keyof typeof messages]
    : undefined;

  return <main className={styles.screen}>
    <section className={styles.brandPanel} aria-label="FrameworkAgentic Control Tower">
      <div className={styles.identity}><span className={styles.mark} aria-hidden="true">F</span><span>FrameworkAgentic</span></div>
      <div className={styles.brandCopy}>
        <p>Control Tower</p>
        <h1>Proyectos y agentes de tu organización</h1>
      </div>
    </section>
    <section className={styles.formPanel} aria-labelledby="login-title">
      <div className={styles.card}>
        <h2 id="login-title">Iniciar sesión</h2>
        <p>Ingresa la credencial asignada por tu organización.</p>
        {message && <p className={styles.error} role="alert">{message}</p>}
        <LoginForm destination={safeDestination(params.next)} />
        <p className={styles.help}>Si necesitas acceso, contacta al administrador de tu organización.</p>
      </div>
    </section>
  </main>;
}
