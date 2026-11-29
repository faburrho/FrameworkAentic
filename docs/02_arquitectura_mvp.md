# Arquitectura MVP — FrameworkAgentic

## 1. Vista lógica

```mermaid
flowchart LR
  UI["Control Tower\nNext.js / TypeScript"] --> API["Platform API\nFastAPI"]
  API --> PG[("PostgreSQL\nfuente transaccional")]
  API --> T["Temporal\nworkflows durables"]
  T --> W["Python workers"]
  W --> LG["LangGraph\nrazonamiento selectivo"]
  W --> OH["OpenHands\nsandbox de coding"]
  OH --> GT["Gitea\nbranch y PR"]
  W --> GW["Model Gateway\nLiteLLM / Ollama"]
  PG --> PRJ["Outbox projector"]
  PRJ --> MG[("MongoDB\nhistórico y conocimiento")]
```

## 2. Límites de responsabilidad

- **FastAPI / plano de control:** autenticación, autorización, APIs y despacho de casos de uso.
- **Dominio modular:** proyectos, agentes, tareas, aprobaciones, presupuestos, incidentes y políticas.
- **Temporal:** estado durable de workflows, timers, reintentos permitidos y recuperación de workers.
- **LangGraph:** razonamiento y planificación cuando una tarea lo requiera; no reemplaza al orquestador.
- **OpenHands:** lectura/edición de repositorios y herramientas de coding dentro de sandbox; no aprueba gasto ni administra infraestructura.
- **PostgreSQL:** verdad de negocio, transacciones, presupuestos, approvals y outbox.
- **MongoDB:** proyecciones de actividad, trazabilidad ampliada, catálogo y documentos saneados.
- **Gitea:** fuente canónica de código, scripts, ramas, PRs y releases versionadas.
- **LiteLLM/Ollama:** ruta controlada a modelos pagados o locales.
- **Qdrant:** índice de contenido aprobado en fase posterior, reconstruible desde fuentes.

## 3. Flujo de tarea

1. La API autentica identidad y valida permisos del proyecto.
2. Crea `WorkItem` y evento outbox dentro de transacción PostgreSQL.
3. El workflow de Temporal valida dependencias, herramientas y política de ejecución.
4. El worker busca una solución certificada; reutiliza si cumple requisitos.
5. Antes de una llamada facturable, FinOps valida aprobación y reserva atómica.
6. Para coding, el adaptador crea workspace efímero y ejecuta OpenHands con repositorio y herramientas permitidas.
7. QA y seguridad evalúan diff y evidencias. El runner crea PR en Gitea con permisos restringidos.
8. El workflow registra resultado y estado; el projector replica eventos a MongoDB.
9. La persona responsable revisa el PR y aprueba cualquier merge/release según política.

## 4. Organización modular inicial

```text
frameworkagentic/
├── apps/control-tower/                 # Next.js
├── services/platform-api/src/aic/
│   ├── domain/                          # entidades e invariantes
│   ├── application/                     # casos de uso
│   ├── ports/                           # interfaces
│   ├── adapters/                        # SQL, Mongo, Temporal, OpenHands, gateway
│   └── transport/http/                  # rutas y esquemas HTTP
├── services/workers/src/aic_workers/
├── packages/contracts/                  # OpenAPI y JSON Schema
├── infra/local/                         # Compose de desarrollo
├── migrations/                          # Alembic
├── docs/
└── scripts/
```

## 5. Contratos de infraestructura y eventos

**Outbox:** `event_id`, `event_type`, `schema_version`, `organization_id`, `project_id`, `aggregate_id`, `occurred_at`, `correlation_id`, `payload`, `published_at`, `attempts`.

**Regla:** el negocio solo escribe PostgreSQL durante la transacción principal. Un proceso idempotente publica/proyecta a MongoDB. Evitar escrituras síncronas duales entre PostgreSQL y MongoDB.

**Seguridad vectorial futura:** los payloads de Qdrant llevan tenant/proyecto/visibilidad y la API revalida autorización después de recuperar candidatos. El filtro vectorial aislado no es una frontera de seguridad.

## 6. Entornos y despliegue

- Local de desarrollo: Compose solo con dependencias necesarias y datos de prueba sintéticos.
- Integración: runners aislados y repositorios de prueba en Gitea.
- Producción/piloto: despliegue tras verificar capacidad, backups, identidad, aislamiento y aprobación operativa.
- No exponer Agent Server a Internet; el worker controla el acceso mediante adapter autenticado y red privada.
- No montar socket Docker del host dentro de OpenHands. Si la PoC requiere Docker para sandboxes, colocar el runner en servicio/nodo separado con permisos mínimos.

## 7. Decisiones por validar antes de código de integración

- Python y Node compatibles y sus versiones fijadas.
- Temporal local/servidor y almacenamiento de historial.
- IdP OIDC / puente con LLDAP.
- Modelo de aislamiento compatible con los recursos del Proxmox.
- Uso de API Python o REST de OpenHands tras PoC.
- Límites de cuota monetaria, tokens y retención de datos.
