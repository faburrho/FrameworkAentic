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

### SW01-06 — Registrar decisiones pendientes

**Entregable:** ADR para identidad OIDC, outbox, control de presupuesto y aislamiento de OpenHands.  
**Aceptación:** cada ADR separa decisión vigente, contexto, alternativas, consecuencias y estado.

### SW01-07 — Crear skeleton de API, workers y UI

**Entregable:** `/health` de liveness/readiness para API, proceso worker mínimo, Next.js con navegación base y cliente de contratos.  
**Aceptación:** los componentes arrancan localmente; health no se usa como evidencia suficiente de que la fábrica completa funciona.

### SW01-08 — Documentar el entorno reproducible

**Entregable:** Compose local, configuración por variables, `.env.example` sin secretos y pasos Windows/Linux.  
**Aceptación:** un desarrollador nuevo puede levantar el entorno usando únicamente documentación; no se incluyen credenciales reales.

## Definition of Done de SW-01

- Código versionado en Gitea y PR revisable.
- Contratos y configuración de toolchain con versiones fijadas.
- Quality gates CI funcionando para el repositorio.
- Secretos ausentes del historial Git y datos de prueba sintéticos.
- ADRs revisables y pendientes asignados.
- Pasos reproducibles para instalación local.

## Dependencias y bloqueos iniciales

- Confirmar el repositorio Gitea destino y permisos de escritura.
- Confirmar el IdP OIDC compatible con LLDAP.
- Confirmar capacidad del host para bases/worker/sandboxes concurrentes.
- Seleccionar primer consumidor piloto y repo permitido (Super AI Mark es el proyecto prioritario según el portafolio; las capacidades comunes permanecen en la fábrica).
