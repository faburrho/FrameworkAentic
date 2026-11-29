# Decisiones y validaciones — FrameworkAgentic

## Decisiones base heredadas del diseño AitomationCore

| ID | Decisión | Estado |
|---|---|---|
| D-01 | Monolito modular Python/FastAPI para plano de control | Base aprobada para diseño |
| D-02 | Temporal administra workflows durables | Base aprobada para diseño |
| D-03 | LangGraph aporta razonamiento; no sustituye Temporal | Base aprobada para diseño |
| D-04 | OpenHands ejecuta coding en sandbox, detrás de `CodingAgentPort` | Selección propuesta; requiere PoC |
| D-05 | PostgreSQL es fuente de verdad y aloja outbox transaccional | Base aprobada para diseño |
| D-06 | MongoDB conserva proyecciones, histórico y conocimiento saneado | Base aprobada para diseño |
| D-07 | Gitea contiene código y scripts versionados; PR como salida de coding | Base aprobada para diseño |
| D-08 | LiteLLM/Ollama son rutas controladas al modelo; Zero Cost First | Base aprobada para diseño |
| D-09 | Qdrant se activa cuando búsqueda semántica sea necesaria | Posterior al primer MVP |
| D-10 | Gasto facturable requiere aprobación humana diaria y reserva previa | Política aprobada por usuario |
| D-11 | Reparaciones DevSecOps autónomas: máximo dos fallos por incidente | Política aprobada por usuario |
| D-12 | Agentes sin acceso a ramas protegidas, host administrador o secretos permanentes | Regla de seguridad de diseño |

## Validaciones que bloquean integración real

1. **Repositorio:** URL, propietario y rama protegida en Gitea.
2. **Identidad:** IdP OIDC y federación real con LLDAP; no asumir que LLDAP emite tokens OIDC.
3. **OpenHands:** fijar SDK/Agent Server, verificar licencia aplicable y ejecutar PoC aislada.
4. **Sandbox:** elegir runner y confirmar que no expone Docker socket del host ni credenciales de Proxmox.
5. **FinOps:** establecer umbrales monetarios y de tokens por organización/proyecto/agente/día; conservar precios versionados.
6. **Retención:** acordar clasificación, retención y eliminación del histórico de MongoDB.
7. **Capacidad:** medir RAM, almacenamiento, CPU y concurrencia antes de desplegar servicios permanentes.
8. **Piloto:** usar Super AI Mark como consumidor prioritario; seleccionar un cambio pequeño sin datos sensibles.
9. **Licencias comerciales:** revisar dependencias antes de distribución SaaS y mantener SBOM.

## ADR template

```markdown
# ADR-NNN: Título
- Estado: propuesto | aceptado | sustituido
- Fecha:
- Decisores:

## Contexto
## Decisión
## Alternativas consideradas
## Consecuencias
## Evidencia / PoC requerida
```
