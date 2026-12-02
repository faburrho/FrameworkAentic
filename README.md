# FrameworkAgentic — inicio de desarrollo

**Proyecto:** AitomationCore AI Software Factory  
**Fase:** SW-01 — Fundamentos del MVP  
**Estado:** estructura inicial de SW01-01  
**Fecha:** 29 de noviembre de 2026

## Propósito

FrameworkAgentic es la plataforma de control y ejecución agéntica reutilizable de AitomationCore. Coordina proyectos, agentes, tareas, aprobaciones y ejecuciones. SaS Citas y Super AI Mark son consumidores; no duplican las capacidades comunes de la fábrica.

## Decisión de producto para el MVP

Construir un monolito modular de control y un worker, con contratos claros para añadir ejecución de código por OpenHands. El primer vertical slice debe registrar un proyecto, crear una tarea, ejecutar un workflow controlado y dejar evidencia consultable. La integración real con OpenHands/Gitea se incorpora después de que la base de control y seguridad esté establecida.

## Documentos

- `docs/00_inicio_desarrollo.md`: objetivo, alcance y criterios de salida.
- `docs/01_requerimientos_mvp.md`: requisitos funcionales y no funcionales.
- `docs/02_arquitectura_mvp.md`: componentes, límites y flujo.
- `docs/03_backlog_sw01.md`: trabajo inicial ordenado y criterios de terminado.
- `docs/04_decisiones_y_pendientes.md`: decisiones vigentes y validaciones pendientes.
- `docs/05_contratos_iniciales.md`: modelos y contratos de integración propuestos.

## Stack aprobado como base de diseño

- Backend y workers: Python, FastAPI, Temporal SDK, LangGraph donde aporte razonamiento.
- Coding agent: OpenHands Software Agent SDK / Agent Server tras una PoC aislada.
- Frontend: Next.js, React y TypeScript.
- Persistencia transaccional: PostgreSQL. Proyección histórica y conocimiento: MongoDB.
- Código y artefactos: Gitea. Gateway de modelos: LiteLLM y Ollama.
- Qdrant queda para una fase posterior; primero se valida búsqueda exacta y de texto.

Las versiones concretas de dependencias se fijarán durante SW-01 y se guardarán en lockfiles. Este paquete no afirma que componentes o infraestructura ya estén desplegados.

## Mapa del monorepo y responsables

| Ruta | Responsabilidad | Responsable |
| --- | --- | --- |
| `apps/control-tower/` | Interfaz web de Control Tower | Pendiente de asignar |
| `services/platform-api/` | Plano de control FastAPI | Pendiente de asignar |
| `services/workers/` | Workers Python | Pendiente de asignar |
| `packages/contracts/` | Contratos OpenAPI y JSON Schema | Pendiente de asignar |
| `infra/local/` | Infraestructura de desarrollo local | Pendiente de asignar |
| `migrations/` | Migraciones de PostgreSQL | Pendiente de asignar |
| `docs/` | Documentación de diseño y backlog | Pendiente de asignar |
| `scripts/` | Scripts de apoyo | Pendiente de asignar |

En `services/platform-api/src/aic/`, la API se organiza en `domain`,
`application`, `ports`, `adapters` y `transport/http`.
Los archivos `.gitkeep` preservan en Git los directorios que todavía
están vacíos.

## Convenciones propuestas para contribuciones

- Ramas de trabajo con el formato `<tipo>/<tarea>-<descripcion>`,
  por ejemplo `chore/sw01-01-estructura-monorepo`.
- Commits con el formato `<tipo>(<area>): <resumen>`,
  por ejemplo `chore(repo): crear estructura inicial`.
- Cada PR referencia la tarea del backlog, describe lo que cambia y
  detalla las verificaciones realizadas.
- Los responsables por área revisan los cambios de sus rutas una vez
  confirmadas sus asignaciones.

Pendiente de confirmar en Gitea: URL y propietario del repositorio,
rama protegida, permisos de escritura y responsables por área.

El repositorio de trabajo está en [GitHub](https://github.com/faburrho/FrameworkAentic). Gitea sigue documentado como destino de integración del MVP.

## Arranque local con Docker

Desde la raíz, con Docker Compose v2 (Docker Desktop en Windows):

El build de Platform API lee el cat?logo central en el repositorio hermano `../Agentic-SDLC-Framework/catalog/agent-factory`. Para otra ubicaci?n, configura `CENTRAL_AGENT_CATALOG_CONTEXT` con la ruta absoluta al cat?logo. En ejecuci?n directa de Python, configura `AGENT_CATALOG_DIR` con esa misma ruta.

```sh
docker compose -f infra/local/compose.yaml up --build --wait
```

- Control Tower: http://localhost:3000
- OpenAPI interactivo: http://localhost:8000/docs
- API: http://localhost:8000/health/live y http://localhost:8000/health/ready

Los puertos se publican en localhost. Para cambiarlos, copia
`infra/local/.env.example` a `infra/local/.env` y añade
`--env-file infra/local/.env` antes de `-f` en el comando.

Si Control Tower no abre, comprueba si `ui` y `api` aparecen como
`healthy` y revisa los logs:

```sh
docker compose -f infra/local/compose.yaml ps -a
docker compose -f infra/local/compose.yaml logs --tail 80 ui api
```

La Control Tower muestra el estado de la API. El worker queda a la
espera de la integración con Temporal.

## Probar SW-02 en Swagger

Abre [Swagger](http://localhost:8000/docs), pulsa **Authorize** e introduce
`frameworkagentic-local` o el valor de `SW02_DEV_TOKEN` de tu entorno.

Para probar varias organizaciones, define SW02_DEV_IDENTITIES en el archivo de entorno local.
Su valor es una lista JSON de objetos con token, organization_id (UUID) y subject. Usa un token
distinto y aleatorio por identidad. Cuando se configura la lista, se desactiva el token de
desarrollo anterior. Platform API deriva la organización del bearer y Control Tower muestra
solo los proyectos de esa sesión. Este mecanismo corresponde al entorno de desarrollo.
Es una identidad de desarrollo para una organización de prueba.

1. En `POST /api/v1/projects`, envía
   `{"key":"PILOTO","name":"Proyecto piloto","description":"APP para ventas"}` y copia el `project_id`.
   Platform API asigna el analista con requirements-analysis y registra borradores en estado
   PENDING. Control Tower abre la vista Requisitos. La revisión aprobada o rechazada se guarda
   con su responsable y fecha. Para el alta inicial se usan plantillas locales.
2. En `POST /api/v1/agents`, envía
   `{"role":"CODING_AGENT","specialty":"backend","config_version":"1.0.0","model_policy":"LOCAL_ONLY"}`.
3. En `POST /api/v1/projects/{project_id}/work-items`, usa el ID del paso 1 y envía
   `{"title":"Validar el entorno","acceptance_criteria":["La API responde"],"status":"READY"}`.
4. Consulta los recursos con sus operaciones `GET`. Para reiniciar y verificar
   persistencia, usa `docker compose -f infra/local/compose.yaml restart db api`
   y repite las consultas cuando la API vuelva a estar saludable.

PostgreSQL guarda los registros y sus eventos de creación en una misma
transacción. Compose usa el volumen `postgres_data` para conservarlos.
El token de desarrollo y las credenciales de Compose son para uso local.
La autenticación OIDC, la asignación de agentes y la ejecución de tareas
quedan pendientes.

## Usar PostgreSQL alojado en Supabase

En Supabase, abre **Connect → Session pooler** y copia la cadena
PostgreSQL. En `infra/local/`, copia `.env.supabase.example` como
`.env.supabase` y completa `SUPABASE_DATABASE_URL` con esa cadena y la
contraseña de la base de datos. Codifica los caracteres reservados de la
contraseña en la URL y conserva `sslmode=require`. También puedes usar
la conexión directa si tu equipo llega a ese host. Configura tu propio
`SW02_DEV_TOKEN` para Swagger.

```sh
docker compose --env-file infra/local/.env.supabase -f infra/local/compose.yaml -f infra/local/compose.supabase.yaml up -d --build --wait
```

En este modo Compose no inicia el PostgreSQL local. La API aplica sus
migraciones al esquema `frameworkagentic` de la base remota. Usa una
base de desarrollo y un usuario con permiso para crear ese esquema y
sus tablas. Los datos que ya existan en el volumen local requieren
una migración aparte. Mantén `.env.supabase` fuera de Git.

La conexión usa credenciales PostgreSQL. Las claves de la API de
Supabase y la URL JWKS se usan para otras integraciones.
