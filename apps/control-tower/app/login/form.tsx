"use client";

import { useState } from "react";
import { connect } from "../actions";
import styles from "./login.module.css";

export function LoginForm({ destination }: { destination: string }) {
  const [visible, setVisible] = useState(false);
  return <form action={connect} className={styles.form}>
    <input type="hidden" name="next" value={destination} />
    <label htmlFor="org-token">Token de acceso</label>
    <div className={styles.tokenField}>
      <input id="org-token" type={visible ? "text" : "password"} name="token" required maxLength={1024}
        autoComplete="off" autoCapitalize="none" spellCheck={false} placeholder="Ingresa tu token" />
      <button type="button" className={styles.reveal} onClick={() => setVisible(!visible)}
        aria-controls="org-token" aria-pressed={visible}>{visible ? "Ocultar" : "Mostrar"}</button>
    </div>
    <button className={styles.submit} type="submit">Entrar a Control Tower</button>
  </form>;
}
