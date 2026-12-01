# Arquitectura del MVP

## Estado actual

Control Tower (Next.js) consulta Platform API (FastAPI). La API guarda proyectos, agentes, tareas y eventos en PostgreSQL. El worker arranca como proceso base. Temporal, MongoDB, OpenHands y los adaptadores de ejecución forman parte del diseño objetivo.

## Componentes objetivo

~~~mermaid
flowchart LR
    Persona[Persona operadora] --> UI[Control Tower]
    UI --> API[Platform API]
    API --> PG[(PostgreSQL)]
    PG --> D[Despachador]
    D --> T[Temporal]
    T --> W[Worker]
    W --> API
    W --> OH[OpenHands aislado]
    OH --> GW[Gateway de modelos]
    GW --> L[Ollama o proveedor autorizado]
    W --> G[Gitea y CI]
    PG --> P[Proyector]
    P --> M[(MongoDB)]
    M --> API
~~~

FastAPI es el plano de control. Sus casos de uso validan permisos, aplican invariantes y escriben en PostgreSQL. Los puertos de dominio aíslan persistencia, orquestación, auditoría y ejecución de los SDK de infraestructura. Temporal conserva el estado de ejecución del workflow. PostgreSQL conserva el estado de negocio que consulta la API.

| Componente | Responsabilidad |
| --- | --- |
| Control Tower | Consultar recursos, solicitar acciones y mostrar evidencias y aprobaciones. |
| Platform API | Resolver tenant, aplicar autorización y exponer contratos HTTP. |
| PostgreSQL | Guardar el estado transaccional y los eventos del outbox. |
| Temporal y worker | Coordinar ejecuciones durables, esperas y reintentos. |
| Proyector y MongoDB | Construir vistas de actividad e histórico para consulta. |
| OpenHands | Preparar cambios de código en un workspace aislado. |
| Gitea y CI | Versionar cambios, validar el diff y presentar el PR para revisión humana. |
| Gateway | Aplicar política de modelo, autorización de gasto y medición. |

La API actual usa una identidad de desarrollo. La identidad OIDC y su relación con LLDAP siguen pendientes de decisión y validación. La ejecución de código requiere la PoC descrita en [OpenHands](OpenHands.md).

[Arquitectura base](../docs/02_arquitectura_mvp.md) · [Requisitos](../docs/01_requerimientos_mvp.md) · [Decisiones abiertas](../docs/04_decisiones_y_pendientes.md)
