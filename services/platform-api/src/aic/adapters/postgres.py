import os
from pathlib import Path
from uuid import uuid4

import psycopg
from psycopg import sql
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb


def connect():
    return psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row, connect_timeout=3)


def migrate():
    with connect() as connection:
        connection.execute("SELECT pg_advisory_xact_lock(20260002)")
        connection.execute("CREATE TABLE IF NOT EXISTS schema_migrations (version text PRIMARY KEY)")
        for path in sorted(Path(os.environ["MIGRATIONS_DIR"]).glob("*.sql")):
            if not connection.execute(
                "SELECT 1 FROM schema_migrations WHERE version = %s", (path.name,)
            ).fetchone():
                connection.execute(path.read_text(encoding="utf-8"))
                connection.execute("INSERT INTO schema_migrations VALUES (%s)", (path.name,))


def insert(connection, table, values):
    query = sql.SQL("INSERT INTO {} ({}) VALUES ({}) RETURNING *").format(
        sql.Identifier(table),
        sql.SQL(", ").join(map(sql.Identifier, values)),
        sql.SQL(", ").join(sql.Placeholder() for _ in values),
    )
    return connection.execute(query, tuple(values.values())).fetchone()


def emit(connection, event_type, organization_id, project_id, aggregate_id, payload, correlation_id):
    insert(connection, "outbox", {
        "event_id": uuid4(),
        "event_type": event_type,
        "organization_id": organization_id,
        "project_id": project_id,
        "aggregate_id": aggregate_id,
        "payload": Jsonb(payload),
        "correlation_id": correlation_id,
    })
