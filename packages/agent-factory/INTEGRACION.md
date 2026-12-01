# Catálogo de agentes de FrameworkAgentic

AitomationCore Enterprise AI Software Factory v1.0 aporta 24 contextos de rol y 30 skills. El paquete se incorpora como catálogo versionado en revisión. El [README de origen](README.md) describe el contenido y su [guía de entrada](AGENTS.reference.md) conserva las instrucciones del proveedor como referencia.

| Artefacto | Encaje en FrameworkAgentic |
| --- | --- |
| [Registro de agentes](registry/agents.json) y [contextos](agents/) | Describen roles y sus versiones. En una futura integración, la Platform API resolverá un agente activo del tenant y la configuración aprobada para ese rol. |
| [Skills](skills/) y [registro compartido](registry/shared-skills.json) | El worker podrá cargar las skills pertinentes para la tarea y la versión asignada del rol. La configuración del host determina los permisos efectivos. |
| [Política empresarial propuesta](policy/enterprise-policy.md) y [perfiles de modelo](registry/model-profiles.json) | La Platform API y el gateway aplicarán la política vigente, las aprobaciones y la reserva de presupuesto. Los perfiles del paquete están deshabilitados y requieren un modelo autorizado para usarse. |
| [Contratos de ejecución](contracts/) | Describen el intercambio propuesto entre el worker y su adaptador de ejecución. La API HTTP y los eventos de dominio se rigen por [SW01-03](../contracts/README.md). |
| [Ejemplos](examples/) | Contienen un DAG y mensajes ilustrativos de ShoppingStore. Sus referencias de autorización son ficticias. |

## Encaje con la orquestación

El flujo previsto conserva a PostgreSQL como fuente transaccional de tareas, aprobaciones, presupuesto y outbox. aitomationcore-ai-engine orquesta el plan, decide cuáles tareas propone despachar y consulta resultados mediante Platform API. FrameworkAgentic autoriza el despacho. Temporal mantiene el historial y coordina la ejecución durable de cada workflow. El worker carga el contexto del rol, las skills pertinentes y las referencias autorizadas del proyecto. El adaptador, por ejemplo OpenHands para código, devuelve evidencias al worker. El workflow registra el resultado y MongoDB recibe la proyección histórica saneada. Gitea conserva las referencias a código y revisiones. Qdrant queda para indexación posterior según la arquitectura del MVP. [Arquitectura](../../docs/02_arquitectura_mvp.md)

Para integrar los contratos, el adaptador deberá traducir `task_id` a `work_item_id` y `tenant_id` a `organization_id`. Los estados del resultado requieren una traducción explícita al dominio. El worker deberá validar la correlación con la ejecución, la identidad del tenant y las evidencias antes de persistir transiciones. La autorización y la asignación se resuelven en el plano de control. [Orquestación](../../WIKI/Orquestacion-de-agentes.md)

El catálogo se incorporó sin activación en clientes ni en el runtime. El intervalo de 60 segundos y los estados del paquete siguen como propuestas del material de origen.

## Validación local

Desde la raíz del repositorio:

~~~powershell
python -B packages/agent-factory/validate.py
~~~

El validador comprueba las referencias a roles y skills y la ausencia de ciclos en el ejemplo. Si el entorno tiene `jsonschema`, también valida los ejemplos contra sus esquemas.

## Skill de orquestación

La [skill AitomationCore AI Engine](skills/aitomationcore-ai-engine/SKILL.md) incorpora la planificación por dependencias y la validación local del segundo ZIP. Usa los IDs de rol y perfiles del catálogo. El ejemplo de certificación se asigna a release-manager. Los estados del plan siguen la política del catálogo, incluidos IN_REVIEW y COMPLETED.

El validador estima si el plan cabe en el presupuesto y propaga los bloqueos por dependencias. Su evaluación es local y el entorno de ejecución conserva la autoridad para autorizar, reservar presupuesto y despachar. El resultado de ejemplo se ajusta al esquema de resultados vigente.
