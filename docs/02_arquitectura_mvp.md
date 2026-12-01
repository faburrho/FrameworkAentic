# Arquitectura MVP — FrameworkAgentic

## 1. Vista lógica

Control Tower es la entrada a la fábrica de agentes. Desde la sesión de su organización, la persona operadora gestiona proyectos y requisitos en FrameworkAgentic y consultará el avance del ciclo de vida y sus ejecuciones a medida que se habiliten los motores.

```mermaid
flowchart LR
  UI["Control Tower\nNext.js / TypeScript"] --> API["Platform API\nFastAPI"]
  API --> PG[("PostgreSQL\nfuente transaccional")]
  S["Agentic SDLC Engine\nciclo de vida del desarrollo"] --> API
  S --> E["aitomationcore-ai-engine\nmotor de orquestación"]
  E --> P["Engine Prompting AI\nmotor de prompts"]
  E --> API
  P --> API
  API --> X["Acceso externo autorizado\nFrameworkAgentic"]
  X --> NET["Internet y servicios externos"]
  API --> T["Temporal\nworkflows durables"]
  T --> W["Python workers"]
  W --> LG["LangGraph\nrazonamiento selectivo"]
  W --> OH["OpenHands\nsandbox de coding"]
  OH --> GT["Gitea\nbranch y PR"]
  W --> GW["Model Gateway\nLiteLLM / Ollama"]
  GW --> X
  PG --> PRJ["Outbox projector"]
  PRJ --> MG[("MongoDB\nhistórico y conocimiento")]
```

## 2. Límites de responsabilidad

- **Control Tower:** entrada de la fábrica por organización. Consulta y gestiona los recursos a través de Platform API.
- **FrameworkAgentic:** plano de control. Platform API autentica, aplica permisos y registra proyectos, requisitos, asignaciones y evidencias.
- **Agentic SDLC Engine:** define las etapas, entregables y criterios para avanzar desde los requisitos aprobados hasta la entrega y el mantenimiento. Solicita la orquestación de sus planes a aitomationcore-ai-engine. Su integración con Platform API queda pendiente.
- **Dominio modular:** proyectos, agentes, tareas, aprobaciones, presupuestos, incidentes y políticas.
- **aitomationcore-ai-engine:** construye el plan, evalúa dependencias, propone asignaciones y solicita el despacho de tareas elegibles mediante Platform API. Consume los resultados para decidir el siguiente paso.
- **Acceso a Internet:** FrameworkAgentic es el puente de salida de Agentic SDLC Engine, aitomationcore-ai-engine y Engine Prompting AI. Los motores se comunican por red privada y token asignado. Cuando necesitan una fuente o un servicio externo, solicitan una operación a Platform API. FrameworkAgentic valida organización, proyecto, operación, destino y presupuesto cuando aplique, usa el adaptador correspondiente y registra el resultado. Los adaptadores de salida y las reglas de red quedan pendientes de implementación.
- **Engine Prompting AI:** prepara los prompts a partir del contexto y las plantillas autorizadas que provee aitomationcore-ai-engine. El orquestador consume este motor. El contrato de intercambio y su integración quedan pendientes.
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
3. El motor resuelve el siguiente paso del plan y solicita el despacho a Platform API. FrameworkAgentic valida dependencias y política, registra la solicitud y la entrega a Temporal. El workflow ejecuta las actividades y coordina esperas y recuperación.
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
├── packages/agent-factory/               # catálogo versionado de roles y skills
├── infra/local/                         # Compose de desarrollo
├── migrations/                          # Alembic
├── docs/
└── scripts/
```

El [catálogo de agentes](../packages/agent-factory/INTEGRACION.md) reúne los roles, skills y contratos de ejecución propuestos para los workers.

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
