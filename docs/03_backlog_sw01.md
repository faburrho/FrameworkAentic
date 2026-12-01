# Backlog inicial — SW-01

## Objetivo del sprint

Dejar el esqueleto de FrameworkAgentic preparado para que SW-02 implemente la API de proyectos, agentes y tareas sobre contratos y políticas revisables.

## Historias y tareas

### SW01-01 — Crear repositorio y estructura del monorepo

**Entregable:** estructura inicial acordada en `02_arquitectura_mvp.md`, README raíz, convenciones de ramas/commits y ownership.  
**Aceptación:** API, workers, UI, contratos, infraestructura y documentación tienen directorios separados; no se crean microservicios por cada bounded context.

### SW01-02 — Fijar toolchain mínima

**Entregable:** `pyproject.toml` + `uv.lock`, `package.json` + lockfile pnpm, configuración TypeScript strict, Ruff y mypy.  
**Aceptación:** versiones compatibles fijadas; no se depende de `latest`; comandos reproducibles documentados.

### SW01-03 — Definir contratos API y eventos

**Entregable:** primer OpenAPI para Projects, Agents y WorkItems; JSON Schema para eventos `ProjectCreated`, `AgentRegistered`, `WorkItemCreated`, `WorkItemStatusChanged`.  
**Aceptación:** identificadores, tenant, timestamps, correlación, versiones de esquema y errores se especifican; validación automática en CI.

### SW01-04 — Definir base de dominio y puertos

**Entregable:** entidades puras `Project`, `Agent`, `WorkItem`; puertos para repositorios, workflow, gateway, audit y coding agent.  
**Aceptación:** dominio no importa frameworks, SDKs, clientes DB ni modelos de proveedor; invariantes iniciales tienen unidad de prueba.

### SW01-05 — Configurar CI de calidad y seguridad

**Entregable:** pipeline Gitea Actions para lint, typecheck, pruebas aplicables, validación OpenAPI y escaneo de secretos/dependencias.  
**Aceptación:** fallo de lint, tipos o secreto bloquea PR; artefactos y versiones quedan trazables.

### SW01-06 — Formalizar decisiones y preparar el plan de implementación

**Entregable:** cuatro ADR y plan versionado en el backlog del proyecto. Adoptar Keycloak OIDC federado con LLDAP, outbox transaccional en PostgreSQL con proyección idempotente a MongoDB, reservas atómicas en PostgreSQL con LiteLLM como control adicional y OpenHands en una VM dedicada con sandbox efímero.

**Primera tarea:** SW01-06.01. El agente planificador registra pasos, responsables, dependencias, entregables, pruebas y puntos de reanudación antes de implementar. Por paso registra el modelo disponible, el motivo de selección, tokens de entrada y salida y costo máximo. Prioriza reutilización y Qwen local cuando resulte apto. Usa Medium para implementación, High para arquitectura y Extra High para problemas complejos justificados.

**Aceptación:** los ADR distinguen selección, implementación y activación. El outbox conserva eventos pendientes ante caídas y evita efectos duplicados. La identidad se activa tras validar permisos y revocación. OpenHands requiere evidencia de aislamiento y capacidad.

### SW01-07 — Autorizar herramientas y ejecutar el backlog interno

**Entregable:** catálogo de herramientas gratuitas, con cuota o de bajo costo en PostgreSQL. La política versionada define operación, destino, proyecto, rol, vigencia y topes. El agente puede ejecutar desde el primer uso si valida la política y reserva cuota, tokens y presupuesto. Si falta cobertura, busca una alternativa autorizada. Si ninguna sirve, guarda el avance y solicita la decisión pendiente.

**Backlog operativo:** cada ejecución mantiene pasos, responsables, dependencias, estados, bloqueos y evidencias propios. El agente inicia solo tras confirmar la toma atómica del paso. Las tareas independientes pueden avanzar en paralelo. Si falta una previa, la asignación queda en `Wait_Agent` y libera al agente. El cierre de una previa dispara la reevaluación y un scheduler del servidor revisa la cola cada 60 segundos como respaldo. Antes de despachar, verificar todas las previas, permisos, recursos y presupuesto.

**Dependencias y aceptación:** SW01-07.01 empieza tras SW01-06.01. El catálogo puede avanzar en paralelo con el ledger. SW01-07.03 requiere catálogo, ledger e identidad validados. Demostrar que una operación preautorizada se ejecuta sin aprobación adicional, una revocada queda bloqueada y los cierres simultáneos o eventos duplicados no duplican la toma. Verificar recuperación tras reinicio y que el director y el agente ven el mismo estado persistido. [Backlog_SW01-07.md](https://chatgpt.com/library?file_id=libfile_7f811c354fc88191b669d24bf7cbc51d&account_id=personal)

### SW01-07A — Crear skeleton de API, workers y UI

**Entregable:** `/health` de liveness/readiness para API, proceso worker mínimo, Next.js con navegación base y cliente de contratos.  
**Aceptación:** los componentes arrancan localmente. El health check acredita el arranque. La operación integral se valida con las pruebas de SW01-06 y SW01-07.

### SW01-08 — Documentar el entorno reproducible

**Entregable:** Compose local, configuración por variables, `.env.example` sin secretos y pasos Windows/Linux.  
**Aceptación:** un desarrollador nuevo puede levantar el entorno usando únicamente documentación; no se incluyen credenciales reales.

## Definition of Done de SW-01

- Código versionado en Gitea y PR revisable.
- Contratos y configuración de toolchain con versiones fijadas.
- Quality gates CI funcionando para el repositorio.
- Secretos ausentes del historial Git y datos de prueba sintéticos.
- Cuatro ADR registrados y evidencias de integración enlazadas. Las activaciones pendientes tienen responsable y condición de cierre.
- Pasos reproducibles para instalación local.

## Dependencias y bloqueos iniciales

- Confirmar el repositorio Gitea destino y permisos de escritura.
- Validar en el entorno de prueba la federación Keycloak con LLDAP y los permisos por proyecto.
- Confirmar capacidad del host para bases/worker/sandboxes concurrentes.
- Seleccionar primer consumidor piloto y repo permitido (Super AI Mark es el proyecto prioritario según el portafolio; las capacidades comunes permanecen en la fábrica).
