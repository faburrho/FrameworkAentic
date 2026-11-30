-- Esquema inicial de FrameworkAentic, basado en migrations/0001_sw02.sql.
-- Ejecutar con un rol autorizado para crear el esquema y sus tablas.
BEGIN;
SELECT pg_advisory_xact_lock(20260002);
CREATE SCHEMA IF NOT EXISTS frameworkagentic;
SET LOCAL search_path TO frameworkagentic;
CREATE TABLE IF NOT EXISTS schema_migrations (version text PRIMARY KEY);

DO $migration$
BEGIN
    IF EXISTS (SELECT 1 FROM schema_migrations WHERE version = '0001_sw02.sql') THEN
        RETURN;
    END IF;

    CREATE TABLE projects (
        organization_id uuid NOT NULL,
        project_id uuid NOT NULL,
        key text NOT NULL,
        name text NOT NULL,
        description text NOT NULL,
        status text NOT NULL DEFAULT 'PLANNING',
        owner_id text NOT NULL,
        created_at timestamptz NOT NULL DEFAULT now(),
        updated_at timestamptz NOT NULL DEFAULT now(),
        version integer NOT NULL DEFAULT 1,
        PRIMARY KEY (organization_id, project_id),
        UNIQUE (organization_id, key)
    );

    CREATE TABLE agents (
        organization_id uuid NOT NULL,
        agent_id uuid NOT NULL,
        role text NOT NULL,
        specialty text NOT NULL,
        config_version text NOT NULL,
        allowed_tools text[] NOT NULL,
        model_policy text NOT NULL,
        status text NOT NULL DEFAULT 'ACTIVE',
        created_at timestamptz NOT NULL DEFAULT now(),
        PRIMARY KEY (organization_id, agent_id)
    );

    CREATE TABLE work_items (
        organization_id uuid NOT NULL,
        project_id uuid NOT NULL,
        work_item_id uuid NOT NULL,
        title text NOT NULL,
        description text NOT NULL,
        acceptance_criteria text[] NOT NULL,
        dependencies uuid[] NOT NULL,
        priority text NOT NULL,
        status text NOT NULL DEFAULT 'DRAFT',
        assigned_agent_id uuid,
        created_by text NOT NULL,
        created_at timestamptz NOT NULL DEFAULT now(),
        version integer NOT NULL DEFAULT 1,
        PRIMARY KEY (organization_id, work_item_id),
        FOREIGN KEY (organization_id, project_id) REFERENCES projects,
        FOREIGN KEY (organization_id, assigned_agent_id) REFERENCES agents
    );

    CREATE INDEX work_items_by_project ON work_items (organization_id, project_id, created_at, work_item_id);

    CREATE TABLE outbox (
        event_id uuid PRIMARY KEY,
        event_type text NOT NULL,
        schema_version integer NOT NULL DEFAULT 1,
        organization_id uuid NOT NULL,
        project_id uuid,
        aggregate_id uuid NOT NULL,
        occurred_at timestamptz NOT NULL DEFAULT now(),
        correlation_id uuid NOT NULL,
        payload jsonb NOT NULL,
        published_at timestamptz,
        attempts integer NOT NULL DEFAULT 0
    );

    INSERT INTO schema_migrations (version) VALUES ('0001_sw02.sql');
END;
$migration$;

COMMIT;
