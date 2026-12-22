from common.factories import (
    accounts_factories as af,
)
from common.factories import (
    projects_factories as pf,
)
from common.factories import (
    workspaces_factories as wf,
)
from django.contrib.auth import get_user_model
from django.test import TestCase

from projects.models import Project

User = get_user_model()


class TestProjectModel(TestCase):
    """Test Project Model"""

    @classmethod
    def setUpTestData(cls):
        cls.workspace_owner = af.create_test_user(username="workspace-owner")
        cls.workspace = wf.create_test_workspace(owner=cls.workspace_owner)

        cls.project = pf.create_test_project(
            workspace=cls.workspace, owner=cls.workspace_owner
        )

    def test_model_entry(self):
        """
        Test Project model data insertion/types/field attributes.
        """
        data = self.project

        self.assertTrue(isinstance(data, Project))
        self.assertEqual(str(data), data.title)
