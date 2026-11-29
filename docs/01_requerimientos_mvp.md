# Requerimientos del MVP

## 1. Usuarios y permisos

| Actor | Capacidades principales |
|---|---|
| Director humano | Priorizar proyectos, revisar estado, aprobar gasto diario y decisiones sensibles |
| Administrador de plataforma | Configurar organizaciones, políticas, conectores y operación |
| Líder de proyecto | Crear work items, asignar agentes y revisar entregas del proyecto autorizado |
| Agente lógico | Ejecutar tareas dentro de herramientas, modelo, presupuesto y proyecto permitidos |
| QA/Seguridad | Validar evidencias y bloquear cambios que no cumplan políticas |

## 2. Requisitos funcionales

| ID | Requisito | Prioridad |
|---|---|---|
| FR-01 | Crear y consultar organizaciones y proyectos con estado y responsable | Must |
| FR-02 | Registrar agentes con rol, especialidad, versión de configuración, herramientas y política de modelo | Must |
| FR-03 | Crear tareas con criterios de aceptación, prioridad, dependencias y proyecto | Must |
| FR-04 | Asignar una tarea a un agente autorizado y conservar el historial de estados | Must |
| FR-05 | Despachar workflows durables a Temporal con claves de idempotencia | Must |
| FR-06 | Emitir eventos de dominio a un outbox PostgreSQL en la misma transacción del cambio | Must |
| FR-07 | Proyectar eventos de forma idempotente a MongoDB para consulta histórica | Must |
| FR-08 | Buscar una solución/script certificado antes de generar trabajo nuevo con LLM | Must |
| FR-09 | Bloquear toda llamada facturable sin aprobación diaria vigente y reserva de presupuesto | Must |
| FR-10 | Detener ejecuciones cuando se agote la cuota aprobada y reportar motivo | Must |
| FR-11 | Registrar incidentes, evidencia, número de intentos y escalamiento | Must |
| FR-12 | Ejecutar tareas de código mediante un puerto desacoplado; el adaptador OpenHands produce rama/PR, no release | Must |
| FR-13 | Publicar estado de tareas y aprobaciones en una interfaz web | Should |
| FR-14 | Ofrecer eventos del estado en tiempo real por SSE cuando se implemente Control Tower | Could |
| FR-15 | Indexar conocimiento aprobado en Qdrant con filtros de ACL validados en aplicación | Later |

## 3. Requisitos de seguridad y operación

- Autenticación OIDC. Confirmar IdP/bridge compatible con LLDAP antes de desplegar.
- Autorización por organización, proyecto y acción; el tenant se obtiene de identidad validada, nunca de texto de agente.
- Aplicar mínimo privilegio a humanos, workers, OpenHands y conectores.
- Secretos fuera del repositorio, prompts, logs y documentos de conocimiento.
- Sandbox efímero por ejecución, usuario no privilegiado, límites CPU/RAM/tiempo y salida de red restringida.
- No entregar Docker socket del host, credenciales Proxmox admin ni tokens permanentes al agente.
- Cada operación externa debe ser idempotente o contar con una estrategia explícita de deduplicación.
- Registrar versión del agente, herramienta, modelo real, commit base, resultado, uso y costo conocido.
- Toda salida a producción y toda acción de seguridad sensible requieren revisión humana.
- Retención de MongoDB y datos excluidos de RAG deben definirse antes del piloto con datos reales.

## 4. Requisitos de calidad

- Dominio independiente de FastAPI, SQLAlchemy, MongoDB, Temporal y SDKs de modelos.
- OpenAPI versionado; contratos JSON Schema versionados.
- Pruebas de unidad para invariantes de dominio; pruebas de integración para persistencia y adaptadores.
- Métricas y logs correlacionados por `trace_id`, `organization_id`, `project_id`, `work_item_id` y `execution_id`.
- Restauración documentada y verificada antes de tratar el sistema como servicio operativo.
- Versiones de dependencias fijadas y licencias revisadas antes de empaquetar/distribuir.

## 5. Criterios de aceptación principales

1. Una identidad de proyecto A no puede leer ni modificar datos del proyecto B.
2. Dos solicitudes concurrentes que compiten por el saldo no exceden el presupuesto aprobado.
3. Una llamada facturable sin aprobación se bloquea antes de llegar al proveedor.
4. El agotamiento de cuota detiene el workflow; no se usa fallback facturable.
5. El reinicio de un worker permite continuar el workflow sin duplicar PRs ni efectos externos.
6. Tras dos fallos de reparación DevSecOps, cualquier tercer intento autónomo se rechaza y se escala.
7. El código generado queda en una rama/PR con SHA y evidencia; no modifica rama protegida.
8. Si MongoDB no está disponible, el evento queda pendiente en outbox y puede reproyectarse sin pérdida ni duplicados.
9. Si Qdrant no está disponible, la plataforma sigue pudiendo hacer búsqueda exacta/textual autorizada.
