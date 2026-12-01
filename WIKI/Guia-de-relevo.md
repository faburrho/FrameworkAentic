# Guía de relevo para agentes

## Antes de cambiar código

1. Revisa `git status --short --branch` y `git log -5 --oneline`. `DEV` es la rama de trabajo en GitHub. Si hay cambios locales, identifica su origen antes de editar los mismos archivos.
2. Confirma la historia y sus criterios en el [backlog](../docs/03_backlog_sw01.md). El punto de pausa es **SW01-06**, que trata los ADR de identidad OIDC, outbox, presupuesto y aislamiento de OpenHands.
3. Ubica la evidencia según la pregunta. El código y las migraciones describen el comportamiento actual. Los contratos fijan la interfaz versionada. La WIKI describe también propuestas que requieren implementación o validación.

## Invariantes que deben sobrevivir a los cambios

| Área | Qué comprobar |
| --- | --- |
| Tenant | Deriva `organization_id` de la identidad autenticada. Acota consultas y asignaciones por organización y, cuando corresponda, por proyecto. |
| Persistencia y eventos | Escribe el recurso y su evento de creación en la misma transacción. Conserva `X-Trace-Id`, `correlation_id` y `schema_version`. |
| Contratos | Si cambias rutas o modelos, regenera OpenAPI y los esquemas con el generador versionado. `WorkItemStatusChanged` está definido y su emisión sigue pendiente. |
| Entorno | Identifica si Compose apunta a PostgreSQL local o a Supabase antes de ejecutar SQL. Mantén las credenciales en archivos locales ignorados y usa datos sintéticos para pruebas. |
| Diseño objetivo | Temporal, proyección a MongoDB, OpenHands y Qdrant requieren integración adicional. Para afirmar que una capacidad funciona, verifica su flujo específico. |

## Evidencia para entregar el turno

- **Contratos:** ejecuta `python scripts/contracts.py --check` con las dependencias y el `PYTHONPATH` indicados en la [guía de contratos](../packages/contracts/README.md).
- **Dominio:** ejecuta `python -m unittest discover -s services/platform-api/tests` con `PYTHONPATH=services/platform-api/src`.
- **Arranque:** consulta `/health/live`, `/health/ready` y `/openapi.json` en el [entorno correspondiente](Despliegue.md). El estado de salud confirma el alcance de esos endpoints.
- **CI:** el [pipeline compartido](../scripts/ci/quality.sh) ejecuta los controles de calidad y guarda evidencia. Distingue una comprobación local de un resultado de CI en GitHub o Gitea.
- **Relevo:** registra la historia, los archivos cambiados, los comandos ejecutados y sus resultados, el commit o PR si existe y el bloqueo concreto que siga abierto.
