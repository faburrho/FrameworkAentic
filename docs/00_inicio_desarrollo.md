# FrameworkAgentic — inicio de desarrollo

## 1. Mandato

Desarrollar la fábrica de agentes de AitomationCore como plataforma transversal, segura, auditable y reutilizable. La fábrica administra el trabajo y los límites de ejecución; los agentes realizan tareas dentro de permisos explícitos; las personas autorizadas conservan la aprobación de gasto facturable, cambios sensibles y releases.

## 2. Resultado que debe demostrar el MVP

Un director humano puede registrar un proyecto y una tarea; el sistema valida permisos, guarda el trabajo en PostgreSQL, despacha un workflow reanudable mediante Temporal, registra actividad y resultados, y muestra el estado en una interfaz. Una tarea de coding se ejecutará en OpenHands solo tras certificar el adaptador y el sandbox; el resultado termina en una rama/PR de Gitea para revisión.

## 3. Alcance del MVP

1. Identidad y autorización básica por organización y proyecto.
2. Registro de proyectos, agentes, asignaciones y work items.
3. Orquestación mediante Temporal y worker Python.
4. Eventos transaccionales con outbox en PostgreSQL y proyección idempotente a MongoDB.
5. Control de llamadas a modelos a través del gateway; cero consumo facturable sin autorización diaria válida.
6. Catálogo inicial de soluciones/scripts certificados en Gitea y búsqueda reutilizable.
7. Integración de OpenHands con sandbox aislado, evidencias y PR, luego de una PoC aprobada técnicamente.
8. Control Tower web mínima para estado, aprobaciones e incidentes.
9. Trazabilidad de ejecuciones, fallos, costos y decisiones.

## 4. Fuera del primer corte

- Microservicios por cada componente o 24 agentes ejecutándose en paralelo.
- Qdrant/RAG semántico antes de demostrar necesidad y control de acceso.
- Autoaprobación de PRs, despliegues o aumentos de presupuesto.
- Acceso de agentes a Proxmox administrador, al socket Docker del host o a secretos persistentes.
- Alta disponibilidad que la infraestructura física no pueda sostener.

## 5. Principios de ejecución

- Zero Cost First: buscar soluciones certificadas y modelos locales antes de solicitar gasto LLM.
- Toda llamada facturable requiere aprobación diaria humana y reserva atómica del presupuesto.
- Al agotarse cuota, aplicar Hard Stop; no cambiar silenciosamente a un proveedor de pago.
- Para incidentes DevSecOps, máximo dos reparaciones autónomas fallidas; luego bloquear y escalar.
- PostgreSQL es fuente de verdad transaccional; MongoDB y Qdrant son proyecciones/índices derivados.
- OpenHands modifica código en un workspace aislado; una persona revisa el PR antes de integración o despliegue.

## 6. Criterios de salida del MVP

- Flujo end-to-end demostrable y reanudable tras reinicio de un worker.
- Ningún efecto externo duplicado al reintentar un workflow.
- Sin acceso entre proyectos fuera de permisos asignados.
- Sin llamadas facturables no autorizadas ni sobreconsumo concurrente del presupuesto.
- Evidencia verificable de código, revisiones, versiones, pruebas y costos.
- Sandbox de coding sin privilegios sobre host/Proxmox, con egress restringido.
- Procedimientos de instalación, recuperación, observabilidad y operación documentados.

## 7. Secuencia

SW-01: contratos, repositorio, CI, modelo inicial y decisiones pendientes.  
SW-02: API y persistencia de proyectos, agentes y tareas.  
SW-03: workflows y worker reanudable; preparar `CodingAgentPort`.  
SW-04: PoC e integración OpenHands + sandbox + Gitea + QA.  
SW-05: FinOps, aprobaciones, hard stop e incidentes.  
SW-06: Control Tower, eventos en vivo y aceptación del vertical slice.

Los seis sprints son una secuencia de planeación; duración y capacidad se ajustan al equipo e infraestructura disponibles.
