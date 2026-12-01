# Estado de FrameworkAgentic al 30 de noviembre de 2026

FrameworkAgentic es el plano de control de la fábrica de agentes de AitomationCore. La base actual permite registrar proyectos, agentes y tareas. La ejecución coordinada de agentes queda en diseño. **SW01-06 y SW01-07 están en pausa mientras se precisan los requisitos con el analista funcional.**

## Qué tenemos

- **Entorno de desarrollo.** Monorepo con Control Tower en Next.js, API en FastAPI y un worker base. Docker Compose permite usar PostgreSQL local o Supabase. Se verificaron el arranque de la API, su endpoint de salud y el OpenAPI servido. [Despliegue](../WIKI/Despliegue.md)
- **Persistencia.** La API guarda proyectos, agentes y tareas en PostgreSQL. Los eventos de creación se escriben en la misma transacción que el recurso. En el esquema `frameworkagentic` de Supabase se verificaron datos sintéticos de un proyecto, dos agentes y tres tareas. [Modelo SQL](../WIKI/Base-de-datos-SQL.md)
- **Contratos y dominio.** OpenAPI para Projects, Agents y WorkItems y cuatro esquemas de eventos. El contrato `WorkItemStatusChanged` está definido y su emisión queda pendiente. Las entidades y los puertos de dominio tienen nueve pruebas unitarias verificadas en Docker. [Contratos](../WIKI/SW01-03.md) · [Dominio](../WIKI/SW01-04.md)
- **Calidad y seguridad.** SW01-05 publicó workflows para GitHub y Gitea con lint, tipos, pruebas, contratos y escaneo de secretos y dependencias. Queda verificar el runner de Gitea y exigir el job para aprobar merges. [CI](../WIKI/SW01-05.md)

SW01-01 a SW01-05 están publicados en `DEV`. En SW01-02, el entorno operativo utiliza npm y `requirements.lock`. Los formatos de toolchain previstos originalmente siguen pendientes. Los diseños complementarios, los backlogs detallados, el tablero y el script de datos de ejemplo están en el árbol local. [Índice de la WIKI](../WIKI/README.md)

El árbol local también incluye el catálogo de 24 roles, la skill de orquestación y sus contratos. El plan de ejemplo se valida en local. La activación de roles y el despacho siguen pendientes. [Catálogo de agentes](../packages/agent-factory/INTEGRACION.md) · [Pendientes vigentes](04_decisiones_y_pendientes.md#pendientes-al-30-de-noviembre-de-2026)

## Qué está diseñado

Temporal y el worker coordinarán las ejecuciones. MongoDB se propone para proyecciones del outbox. OpenHands se evaluará en un entorno aislado para tareas de código. Qdrant queda previsto para una fase posterior al primer MVP. [Arquitectura](../WIKI/Arquitectura.md) · [Orquestación](../WIKI/Orquestacion-de-agentes.md)

## Qué revisar con el analista funcional

| Tema | Definición pendiente |
| --- | --- |
| Inicio de SW01-06.01 | Fuente del cupo inicial del planificador y cómo se comprueba. Las estimaciones pueden quedar en `null` cuando se desconocen. Cada llamada requiere una reserva previa. |
| Aprobación y autonomía | Quién aprueba qué versión del plan, cómo se registra la autorización y qué ocurre si una política se revoca entre la reserva y la llamada. |
| Cola y recuperación | Responsabilidad de la vista Backlog, toma atómica, recuperación de avisos perdidos y reconciliación después de una caída. El tablero actual es de seguimiento manual en el navegador. |

Al retomar, el primer entregable previsto es **SW01-06.01**, el plan versionado de implementación. Los backlogs detallan las decisiones, las dependencias y las pruebas que deben acordarse antes de activar el despacho. [SW01-06](Backlog_SW01-06.md) · [SW01-07](Backlog_SW01-07.md) · [Tablero](Tablero_SW01.html)
