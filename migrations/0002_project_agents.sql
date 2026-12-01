CREATE TABLE project_agents (
    organization_id uuid NOT NULL,
    project_id uuid NOT NULL,
    agent_id uuid NOT NULL,
    role_id text NOT NULL,
    role_version text NOT NULL,
    agent_config_version text NOT NULL,
    skills jsonb NOT NULL,
    updated_by text NOT NULL,
    updated_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (organization_id, project_id, agent_id),
    FOREIGN KEY (organization_id, project_id) REFERENCES projects,
    FOREIGN KEY (organization_id, agent_id) REFERENCES agents,
    CHECK (jsonb_typeof(skills) = 'array')
);

CREATE INDEX project_agents_by_project
    ON project_agents (organization_id, project_id, updated_at, agent_id);

-- Preserve historical assignments while requiring project membership for new ones.
ALTER TABLE work_items ADD CONSTRAINT work_items_project_agent_fk
    FOREIGN KEY (organization_id, project_id, assigned_agent_id)
    REFERENCES project_agents NOT VALID;
