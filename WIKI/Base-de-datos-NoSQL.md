# Diseño NoSQL · MongoDB

MongoDB se propone para vistas documentales e histórico consultable. El proyector deriva los documentos de eventos versionados de PostgreSQL. El Compose actual todavía no declara MongoDB ni el proyector.

| Colección propuesta | Identidad e índices | Uso |
| --- | --- | --- |
| `activity_events` | Único por `organization_id + event_id`; consulta por `organization_id + project_id + occurred_at`. | Línea de tiempo saneada del proyecto. |
| `work_item_views` | Único por `organization_id + project_id + work_item_id`. | Vista de lectura con último estado y versión aplicada. |
| `knowledge_entries` | Identidad por organización, proyecto y documento; búsqueda por visibilidad y etiquetas. | Referencias aprobadas a evidencias y soluciones reutilizables. |

## Auditoría HTTP de Platform API

La colección [api_transactions](../infra/local/mongodb/api-transactions.json) guarda metadatos saneados de una solicitud autenticada por documento. Su campo trace_id reutiliza el GUID devuelto por Platform API en X-Trace-Id. organization_id y operator provienen de la identidad validada, project_id se obtiene del recurso autorizado y occurred_at es una fecha BSON en UTC. Para operaciones de organización, project_id es null.

El productor registra el método y la plantilla de ruta en request, el código HTTP, la duración y el código de error controlado en response, y el servicio y la operación en backend. Los cuerpos HTTP, credenciales, cabeceras y cadenas de consulta quedan fuera del documento. Las solicitudes sin identidad requieren un registro operativo separado.

Platform API podrá consultar por organización y proyecto con cursor descendente de occurred_at y trace_id. El índice único permite reintentar la proyección con upsert e inserción condicional por organization_id y trace_id. Este histórico registra solicitudes HTTP. activity_events conserva los eventos de negocio. La escritura y el endpoint de consulta quedan para la implementación del backend.

## Proyección y recuperación

Valida el tipo y la versión del evento, aplica una lista permitida de campos y realiza un upsert por identidad. Para vistas de estado, compara la versión del agregado antes de aplicar cambios. Los eventos repetidos conservan una sola entrada y los atrasados no sobrescriben una vista más reciente. Confirma el avance del consumidor después de persistir. Si falla antes de confirmar, repite la escritura idempotente.

Una reconstrucción parte de eventos retenidos o de un snapshot consistente de PostgreSQL más eventos posteriores. El proyector debe exponer el último avance y la edad del evento pendiente más antiguo. Las colecciones por tenant se consultan a través de la API, que revalida permisos.

Los campos de expiración, si se aprueban, usan BSON Date y un índice TTL separado. La retención de auditoría y la eliminación por tenant requieren una política acordada. El contenido saneado excluye credenciales y prompts sensibles. [Índices únicos](https://www.mongodb.com/docs/manual/core/index-unique/) · [Índices TTL](https://www.mongodb.com/docs/manual/core/index-ttl/)

[Qdrant](Base-de-datos-Vectorial.md) queda como extensión posterior para recuperar documentos aprobados. La API comprobará tenant, proyecto y visibilidad antes de devolver resultados.
