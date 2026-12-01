# Diseño de base de datos vectorial · Qdrant

Qdrant se propone para recuperar fragmentos de conocimiento aprobado por similitud semántica. Su incorporación corresponde a FR-15, después del primer MVP. PostgreSQL conserva el estado de negocio y MongoDB proyecta el catálogo de conocimiento saneado. El índice vectorial se puede reconstruir a partir de las fuentes aprobadas. [Requisitos](../docs/01_requerimientos_mvp.md) · [Decisión D-09](../docs/04_decisiones_y_pendientes.md)

~~~mermaid
flowchart LR
    S[Documento aprobado] --> I[Indexador]
    I --> E[Modelo de embeddings]
    E --> Q[(Qdrant)]
    U[Usuario] --> A[Platform API]
    A --> E
    A -->|Consulta con filtros| Q
    Q -->|IDs y puntuación| A
    A -->|Permisos vigentes y fragmento autorizado| C[Catálogo y fuente]
    A -->|Resultados autorizados| U
~~~

## Colección propuesta

Cada punto representa un fragmento. El modelo de embeddings, su dimensión y la métrica se fijarán tras evaluar consultas representativas en español. La consulta y los fragmentos deben usar la misma versión del modelo. Cuando cambie la dimensión o el modelo, se construye una colección nueva y se cambia el alias después de validar la cobertura.

| Campo | Uso |
| --- | --- |
| `point_id` | UUID determinista derivado de organización, proyecto, documento, revisión, fragmento y versión de embeddings. Permite repetir el upsert. |
| Vector | Embedding del fragmento saneado. |
| `organization_id`, `project_id`, `visibility` | Metadatos para acotar la consulta con filtros e índices de payload. |
| `document_id`, `document_revision`, `chunk_index` | Referencia a la fuente y revisión para recuperar el fragmento autorizado. |
| `embedding_version` | Identifica el modelo y la configuración usados para construir el vector. |

Qdrant conserva vectores y referencias. El texto se recupera desde la fuente autorizada. Los filtros por payload ayudan a limitar la búsqueda. [Patrón multitenant de Qdrant](https://qdrant.tech/documentation/manage-data/multitenancy/)

## Indexación y búsqueda

1. El indexador consume cambios de fuentes aprobadas, sanea el texto, divide el documento en fragmentos y hace upsert. Reprocesar una revisión conserva los mismos IDs. Al retirar una fuente, elimina sus puntos. Al reemplazarla, retira los de la revisión anterior.
2. La API obtiene el tenant y los proyectos permitidos de la identidad autenticada. Genera el embedding de la consulta y filtra candidatos por tenant, proyecto y visibilidad.
3. Antes de devolver cada fragmento, la API verifica el permiso vigente, el estado de aprobación y la revisión activa en la fuente. Así, una revocación surte efecto aunque el índice todavía contenga puntos obsoletos.
4. Si Qdrant o el modelo de embeddings no responden, la API mantiene disponible la búsqueda exacta o textual autorizada.

## Verificación para el piloto

- Probar búsquedas entre dos organizaciones y permisos revocados con puntos presentes en el índice.
- Comprobar que un reintento de indexación no duplica puntos y que una reconstrucción recupera las revisiones activas.
- Medir latencia, relevancia de resultados y retraso de indexación frente a la búsqueda textual. Verificar la alternativa textual durante una caída de Qdrant.

[Modelo SQL](Base-de-datos-SQL.md) · [Catálogo NoSQL](Base-de-datos-NoSQL.md)
