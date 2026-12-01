-- Datos sintéticos para la organización de desarrollo de Docker Compose.
BEGIN;

INSERT INTO frameworkagentic.projects (
    organization_id, project_id, key, name, description, owner_id
) VALUES (
    '00000000-0000-0000-0000-000000000001',
    '00000000-0000-4000-8000-000000003001',
    'DEMO-WIKI', 'Proyecto de demostración',
    'Ejemplos para consultar desde la API y el editor de tablas.', 'local-developer'
)
ON CONFLICT (organization_id, project_id) DO NOTHING;

INSERT INTO frameworkagentic.agents (
    organization_id, agent_id, role, specialty, config_version, allowed_tools, model_policy
) VALUES
    ('00000000-0000-0000-0000-000000000001', '00000000-0000-4000-8000-000000003011',
     'CODING_AGENT', 'backend', '1.0.0', ARRAY['read_repository', 'run_tests'], 'LOCAL_ONLY'),
    ('00000000-0000-0000-0000-000000000001', '00000000-0000-4000-8000-000000003012',
     'QA_AGENT', 'validación de contratos', '1.0.0', ARRAY['read_repository', 'run_tests'], 'LOCAL_ONLY')
ON CONFLICT (organization_id, agent_id) DO NOTHING;

INSERT INTO frameworkagentic.work_items (
    organization_id, project_id, work_item_id, title, description,
    acceptance_criteria, dependencies, priority, status, assigned_agent_id, created_by
) VALUES
    ('00000000-0000-0000-0000-000000000001', '00000000-0000-4000-8000-000000003001',
     '00000000-0000-4000-8000-000000003021', 'Revisar el contrato OpenAPI',
     'Comparar el contrato publicado con las rutas de la API.',
     ARRAY['El contrato documenta Projects, Agents y WorkItems.'],
     ARRAY[]::uuid[], 'P1', 'READY', '00000000-0000-4000-8000-000000003011', 'local-developer'),
    ('00000000-0000-0000-0000-000000000001', '00000000-0000-4000-8000-000000003001',
     '00000000-0000-4000-8000-000000003022', 'Validar los esquemas de eventos',
     'Comprobar los esquemas después de revisar el contrato HTTP.',
     ARRAY['Los cuatro esquemas pasan la validación.'],
     ARRAY['00000000-0000-4000-8000-000000003021']::uuid[], 'P1', 'DRAFT', NULL, 'local-developer'),
    ('00000000-0000-0000-0000-000000000001', '00000000-0000-4000-8000-000000003001',
     '00000000-0000-4000-8000-000000003023', 'Preparar evidencia de las pruebas',
     'Registrar los resultados de las pruebas de dominio.',
     ARRAY['Se incluyen los comandos ejecutados y sus resultados.'],
     ARRAY[]::uuid[], 'P2', 'DRAFT', '00000000-0000-4000-8000-000000003012', 'local-developer')
ON CONFLICT (organization_id, work_item_id) DO NOTHING;

COMMIT;
