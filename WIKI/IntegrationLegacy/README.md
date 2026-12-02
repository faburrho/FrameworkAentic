# Integración de AGENTIC con FrameworkAgentic

Platform API usa el catálogo central de AGENTIC para listar roles y resolver sus skills al asignar agentes a proyectos. El build local ya fue verificado contra el checkout hermano de AGENTIC. La prueba completa de asignación por HTTP y el consumo de una versión publicada en CI quedan pendientes.

## Diseño UML

- [Componentes y construcción de la imagen](componentes_AGENTIC.puml)
- [Secuencia de consulta y asignación](asignacion_AGENTIC.puml)

## Origen del catálogo

AGENTIC mantiene `catalog/agent-factory/` con `registry/agents.json`, `registry/shared-skills.json` y los `skills/<skill>/SKILL.md`. También conserva los contextos, perfiles de modelo, contratos y ejemplos usados para validar el catálogo. Platform API incorpora `registry/` y `skills/` desde el contexto de build `central_catalog` y lee la copia de la imagen en `/app/agent-catalog`. La configuración se establece mediante `AGENT_CATALOG_DIR`, que es obligatoria para el cargador. [Compose](../../infra/local/compose.yaml) · [Dockerfile](../../services/platform-api/Dockerfile) · [Cargador](../../services/platform-api/src/aic/transport/http/agent_catalog.py)

FrameworkAgentic autentica al solicitante y aplica el ámbito de organización y proyecto. Al asignar un agente activo, la API resuelve el rol y valida las skills solicitadas contra el catálogo. PostgreSQL guarda el ID y la versión del rol, la versión de configuración del agente y las versiones de las skills. El mapeo SDLC candidato queda fuera de la resolución de roles. La autorización y el despacho corresponden a Platform API. La ejecución de skills por el worker y el despacho a Temporal quedan pendientes. [Asignación HTTP](../../services/platform-api/src/aic/transport/http/resources.py) · [Orquestación](../Orquestacion-de-agentes.md)

## Prueba local

Desde la raíz de FrameworkAgentic, con el repositorio `Agentic-SDLC-Framework` al mismo nivel:

```powershell
docker compose -f infra/local/compose.yaml config --format json |
  ConvertFrom-Json |
  ForEach-Object { $_.services.api.build.additional_contexts.central_catalog }
docker compose -f infra/local/compose.yaml up -d --build --wait api
```

La primera orden debe mostrar la ruta al catálogo de AGENTIC. Si el checkout está en otra ubicación, establece `CENTRAL_AGENT_CATALOG_CONTEXT` con la ruta absoluta a `catalog/agent-factory` antes de ejecutar Compose. Para ejecutar Platform API directamente con Python, configura `AGENT_CATALOG_DIR` con esa ruta.

En [Swagger local](http://localhost:8000/docs), autoriza con el token de desarrollo configurado.

1. Ejecuta `GET /api/v1/agent-catalog/roles`. Debe devolver HTTP 200 y 24 roles en la versión probada. Anota la versión de `requirements-analysis` del rol `AIC-AG-005`.
2. Crea un proyecto y un agente de prueba mediante los endpoints `POST /api/v1/projects` y `POST /api/v1/agents`. Usa los IDs devueltos. [Ejemplos de datos](../../README.md#probar-sw-02-en-swagger)
3. Envía `{"role_id":"AIC-AG-005"}` a `PUT /api/v1/projects/{project_id}/agents/{agent_id}`. Debe devolver HTTP 200, la versión del rol y la versión esperada de la skill.
4. Repite el `PUT` con `{"role_id":"AIC-AG-005","skills":["skill-inexistente"]}`. Debe devolver HTTP 422. Verifica con `GET /api/v1/projects/{project_id}/agents` que la asignación válida permanece registrada.

## Estado y retiro del catálogo anterior

| Comprobación | Estado |
| --- | --- |
| Construcción de la imagen y carga del catálogo central durante el build | PASS |
| Igualdad de los 24 roles y sus versiones de skills con el catálogo anterior | PASS |
| Pruebas unitarias de Platform API | PASS, 9 pruebas |
| Validación estática del catálogo central | PASS, 24 perfiles, 30 skills y DAG acíclico |
| Validación de contratos | NOT_RUN, falta `jsonschema` en el entorno usado |
| Prueba de asignación por HTTP descrita arriba | Pendiente |
| Publicación y fijación de una versión del catálogo para CI y despliegue | Pendiente |

Conserva `packages/agent-factory/` hasta completar las pruebas de aceptación, preservar el inventario local `CATALOGO-SKILLS.md`, actualizar las referencias y comprobar que CI y despliegues puedan construir con una versión publicada y su SHA-256 fijado.
