import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from aic.domain.entities import Agent, Priority, Project, ProjectStatus, WorkItem, WorkItemStatus


class EntityTests(unittest.TestCase):
    def setUp(self):
        self.organization = uuid4()
        self.now = datetime(2026, 11, 29, tzinfo=timezone.utc)
        self.project = Project(
            organization_id=self.organization, project_id=uuid4(), key="AIC-01",
            name="Proyecto inicial", owner_id="owner", created_at=self.now, updated_at=self.now,
        )
        self.agent = Agent(
            organization_id=self.organization, agent_id=uuid4(), role="CODING_AGENT",
            specialty="backend", config_version="1.0.0", model_policy="LOCAL_FIRST",
            created_at=self.now, allowed_tools=("read_repository",),
        )
        self.item = WorkItem(
            organization_id=self.organization, project_id=self.project.project_id,
            work_item_id=uuid4(), title="Tarea inicial", acceptance_criteria=("Pruebas pasan",),
            created_by="owner", created_at=self.now,
        )

    def test_defaults_match_the_contract(self):
        self.assertEqual(self.project.status, ProjectStatus.PLANNING)
        self.assertEqual(self.item.status, WorkItemStatus.DRAFT)
        self.assertEqual(self.item.priority, Priority.P1)
        self.assertEqual(self.item.version, 1)

    def test_project_rejects_invalid_key_and_chronology(self):
        with self.assertRaisesRegex(ValueError, "key"):
            replace(self.project, key="proyecto con espacios")
        with self.assertRaisesRegex(ValueError, "updated_at"):
            replace(self.project, updated_at=self.now - timedelta(seconds=1))

    def test_timestamps_require_a_timezone(self):
        with self.assertRaisesRegex(ValueError, "created_at"):
            replace(self.agent, created_at=self.now.replace(tzinfo=None))

    def test_agent_rejects_missing_version_and_blank_tool(self):
        with self.assertRaisesRegex(ValueError, "config_version"):
            replace(self.agent, config_version="")
        with self.assertRaisesRegex(ValueError, "allowed_tools"):
            replace(self.agent, allowed_tools=(" ",))

    def test_task_requires_criteria_and_valid_version(self):
        for criteria in ((), (" ",)):
            with self.subTest(criteria=criteria):
                with self.assertRaisesRegex(ValueError, "acceptance_criteria"):
                    replace(self.item, acceptance_criteria=criteria)
        with self.assertRaisesRegex(ValueError, "version"):
            replace(self.item, version=0)

    def test_task_rejects_duplicate_and_self_dependencies(self):
        dependency = uuid4()
        with self.assertRaisesRegex(ValueError, "únicos"):
            replace(self.item, dependencies=(dependency, dependency))
        with self.assertRaisesRegex(ValueError, "propia tarea"):
            replace(self.item, dependencies=(self.item.work_item_id,))

    def test_dependency_scope_requires_same_project_and_tenant(self):
        dependency = replace(self.item, work_item_id=uuid4())
        self.item.validate_dependency_scope(dependency)
        for other in (replace(dependency, project_id=uuid4()), replace(dependency, organization_id=uuid4())):
            with self.assertRaisesRegex(ValueError, "organización y proyecto"):
                self.item.validate_dependency_scope(other)

    def test_assignment_is_tenant_scoped_and_idempotent(self):
        with self.assertRaisesRegex(ValueError, "organización"):
            self.item.assign_to(replace(self.agent, organization_id=uuid4()))
        assigned = self.item.assign_to(self.agent)
        self.assertIsNone(self.item.assigned_agent_id)
        self.assertEqual(assigned.assigned_agent_id, self.agent.agent_id)
        self.assertEqual(assigned.version, self.item.version + 1)
        self.assertIs(assigned.assign_to(self.agent), assigned)

    def test_unknown_enum_values_are_rejected(self):
        with self.assertRaises(ValueError):
            WorkItemStatus("UNKNOWN")
        with self.assertRaises(ValueError):
            Priority("P9")


if __name__ == "__main__":
    unittest.main()
