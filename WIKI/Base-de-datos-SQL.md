# Diseño SQL · PostgreSQL

## Modelo implementado

~~~mermaid
erDiagram
    PROJECTS ||--o{ WORK_ITEMS : contiene
    AGENTS o|--o{ WORK_ITEMS : asignacion_opcional
    PROJECTS {
        uuid organization_id PK
        uuid project_id PK
        text key
        integer version
    }
    AGENTS {
        uuid organization_id PK
        uuid agent_id PK
        text config_version
    }
    WORK_ITEMS {
        uuid organization_id PK
        uuid work_item_id PK
        uuid project_id FK
        uuid assigned_agent_id FK
        uuid_array dependencies
        integer version
    }
    OUTBOX {
        uuid event_id PK
        uuid organization_id
        uuid project_id
        uuid aggregate_id
        uuid correlation_id
        integer schema_version
        jsonb payload
        timestamptz published_at
        integer attempts
    }
    SCHEMA_MIGRATIONS {
        text version PK
    }
~~~

Las claves foráneas de `work_items` incluyen `organization_id`. La clave de proyecto es única dentro de la organización. El índice `work_items_by_project` soporta listados por organización y proyecto ordenados por creación e ID. La API comprueba que las dependencias existan dentro del mismo proyecto. Las dependencias se guardan como un arreglo de UUID.

La API escribe el recurso y su evento de creación en una sola transacción. El outbox conserva una referencia lógica al agregado, con `project_id` opcional para eventos de agente. `schema_migrations` registra las migraciones aplicadas. La [migración inicial](../migrations/0001_sw02.sql) contiene el DDL y el [script autónomo](../infra/local/frameworkagentic.schema.sql) prepara el esquema `frameworkagentic`.

## Evolución propuesta

- Añadir ejecuciones, aprobaciones y reservas de gasto con claves que incluyan el tenant. Mantener el estado de negocio en PostgreSQL.
- Aplicar concurrencia optimista mediante la versión esperada al actualizar tareas. Incorporar la transición y el evento en la misma transacción.
- Separar roles para migraciones, API y proyección. Restringir el acceso al esquema y consultar por tenant. Evaluar RLS antes de cualquier acceso directo por Data API.
- Medir consultas de outbox y diseñar índices para pendientes. Definir retención, restauración y política para consumidores múltiples antes de limpiar eventos.
