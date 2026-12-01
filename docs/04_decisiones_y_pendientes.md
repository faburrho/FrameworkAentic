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

## Pendientes al 30 de noviembre de 2026

La referencia publicada en DEV llega a SW01-05. El árbol local incorpora el catálogo de 24 roles, la skill AitomationCore AI Engine y los esquemas de plan, tarea y resultado. Pasaron las 11 pruebas del validador local y se verificaron cuatro ejemplos contra sus esquemas. La API registra proyectos, agentes y tareas con sus eventos de creación. El worker todavía arranca como proceso base. [Estado de la versión](Resumen-estado-FrameworkAgentic.md) · [Catálogo de agentes](../packages/agent-factory/INTEGRACION.md)

SW01-06 y SW01-07 continúan en pausa para definición funcional. Los responsables de la tabla son roles propuestos del catálogo. La asignación de personas y la autorización de activación se registran al retomar.

| Referencia | Pendiente y responsable propuesto | Criterio de cierre |
| --- | --- | --- |
| SW01-06.01 | **Plan versionado.** Agent Orchestrator y Business Analyst acuerdan el cupo inicial, su fuente, quién aprueba cada versión y cómo se guardan las estimaciones desconocidas. Preparan el plan real con los contratos del catálogo. | Plan registrado por proyecto con roles, dependencias, estimaciones, aprobación y puntos de reanudación verificables. |
| SW01-06.02 | **Cuatro ADR.** Enterprise Architect documenta identidad, outbox, reservas y OpenHands. | Cada ADR enlaza su prueba y registra el estado de la decisión y de la activación. |
| SW01-06.03 | **Presupuesto y aprobaciones.** FinOps Engineer y Backend Engineer concretan topes, tarifas y el ledger de PostgreSQL. AI Control Tower revisa la revocación entre reserva y llamada. | Probar reserva atómica bajo concurrencia, denegación por revocación o vencimiento y conciliación de uso. La persona autorizada aprueba el consumo facturable. |
| SW01-06.04 | **Outbox y proyección.** Backend Engineer e Integration Engineer completan el consumo idempotente hacia MongoDB y acuerdan clasificación, retención y eliminación de datos. | Recuperar eventos tras caída y reinicio con un solo efecto por event_id y evidencia de retención acordada. |
| SW01-06.05 | **Identidad.** Security Engineer e Integration Engineer validan Keycloak OIDC con LLDAP y permisos por organización y proyecto. | Demostrar acceso válido, denegación entre organizaciones y revocación efectiva de una sesión. |
| SW01-06.06 | **PoC OpenHands.** DevSecOps Engineer y SRE Engineer fijan la versión, revisan la licencia y prueban capacidad y aislamiento del sandbox en VM dedicada. | Evidencia de aislamiento del host, credenciales temporales, red acotada, capacidad, limpieza y recuperación. |
| SW01-07.01 a .03 | **Catálogo de herramientas y autorización.** Security Engineer, FinOps Engineer y Backend Engineer versionan políticas y las conectan al ledger. El diseño del catálogo puede avanzar junto al ledger tras SW01-06.01. | Una operación cubierta se ejecuta con autorización verificable y una revocada queda bloqueada antes de invocar el adaptador. |
| SW01-07.04 y .05 | **Cola, estado y ejecución.** Agent Orchestrator y Backend Engineer conectan el catálogo y los contratos al worker de Temporal, con toma atómica, revalidación, checkpoints y trazabilidad. QA Engineer valida también la vista Backlog. | Demostrar aislamiento por tenant, dependencias satisfechas, persistencia del cambio de estado y su evento, un solo despacho ante duplicados y recuperación tras reinicio. |
| SW01-06.07 y .08 | **Prueba integral y decisión de activación.** QA Engineer ejecuta el flujo con proveedor simulado y AI Control Tower revisa la evidencia. AI Factory Director coordina la selección del piloto con la persona responsable. | Evidencia de rechazo, expiración, pausa, reanudación y auditoría. Seleccionar un cambio acotado de Super AI Mark en un repositorio permitido. |

### Cierres transversales

- **Repositorio y CI.** Confirmar propietario y responsables por área, URL y permisos de Gitea, rama protegida y runner. Verificar que un job fallido bloquea el merge. [CI](../WIKI/SW01-05.md)
- **Toolchain y entorno.** Resolver la diferencia registrada entre npm y requirements.lock y los formatos pnpm y uv del backlog. Verificar el arranque reproducible con la documentación de Windows y Linux. [Toolchain](../WIKI/SW01-02.md) · [Despliegue](../WIKI/Despliegue.md)
- **Adaptadores de proveedor.** Codex y Claude Code quedan como candidatos para CodingAgentPort, y DeepSeek como candidato para ModelGatewayPort. Implementar y probar cada adaptador si se aprueba su uso. Verificar aislamiento, normalización de evidencias y conciliación de consumo antes de habilitarlo. [Puertos](../services/platform-api/src/aic/ports/execution.py)
- **Distribución y fase posterior.** Revisar licencias y mantener el SBOM antes de distribución SaaS. Qdrant queda para la fase de búsqueda semántica. [Diseño vectorial](../WIKI/Base-de-datos-Vectorial.md)

[Detalle de SW01-06](Backlog_SW01-06.md) · [Detalle de SW01-07](Backlog_SW01-07.md)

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
