CREATE TABLE project_requirements (
    organization_id uuid NOT NULL,
    project_id uuid NOT NULL,
    requirement_id uuid NOT NULL,
    agent_id uuid NOT NULL,
    code text NOT NULL,
    title text NOT NULL,
    description text NOT NULL,
    status text NOT NULL DEFAULT 'PENDING',
    created_at timestamptz NOT NULL DEFAULT now(),
    reviewed_by text,
    reviewed_at timestamptz,
    PRIMARY KEY (organization_id, project_id, requirement_id),
    UNIQUE (organization_id, project_id, code),
    FOREIGN KEY (organization_id, project_id, agent_id) REFERENCES project_agents,
    CHECK (status IN ('PENDING', 'APPROVED', 'REJECTED')),
    CHECK (
        (status = 'PENDING' AND reviewed_by IS NULL AND reviewed_at IS NULL)
        OR (status IN ('APPROVED', 'REJECTED') AND reviewed_by IS NOT NULL AND reviewed_at IS NOT NULL)
    )
);
