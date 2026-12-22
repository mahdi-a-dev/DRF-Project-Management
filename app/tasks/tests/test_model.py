from common.factories import (
    accounts_factories as af,
)
from common.factories import (
    projects_factories as pf,
)
from common.factories import (
    tasks_factories as tf,
)
from common.factories import (
    workspaces_factories as wf,
)
from django.contrib.auth import get_user_model
from django.test import TestCase

from tasks.models import Task

User = get_user_model()


class TestTaskModel(TestCase):
    """Test Task Model"""

    @classmethod
    def setUpTestData(cls):
        cls.workspace_owner = af.create_test_user(username="workspace-owner")
        cls.workspace = wf.create_test_workspace(owner=cls.workspace_owner)
        cls.project = pf.create_test_project(
            workspace=cls.workspace, owner=cls.workspace_owner
        )
        cls.task = tf.create_test_task(
            project=cls.project,
            created_by=cls.workspace_owner,
            assigned_to=cls.workspace_owner,
        )

    def test_model_entry(self):
        """
        Test Task model data insertion/types/field attributes.
        """
        data = self.task

        self.assertTrue(isinstance(data, Task))
        self.assertEqual(
            str(data), f"{data.title} created by {data.created_by.username}"
        )
