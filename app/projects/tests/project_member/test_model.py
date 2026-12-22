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

from projects.models import ProjectMember

User = get_user_model()


class TestProjectMemberModel(TestCase):
    """Test ProjectMember Model"""

    @classmethod
    def setUpTestData(cls):
        cls.workspace_owner = af.create_test_user(username="workspace-owner")
        cls.workspace = wf.create_test_workspace(owner=cls.workspace_owner)

        cls.project = pf.create_test_project(
            workspace=cls.workspace, owner=cls.workspace_owner
        )
        cls.member = af.create_test_user()
        cls.workspace_member = wf.create_test_workspace_member(
            workspace=cls.workspace, user=cls.member
        )
        cls.project_member = pf.create_test_project_member(
            project=cls.project, user=cls.member
        )

    def test_model_entry(self):
        """
        Test ProjectMember model data insertion/types/field attributes.
        """
        data = self.project_member

        self.assertTrue(isinstance(data, ProjectMember))
        self.assertEqual(str(data), f"{data.user_id} - {data.project.title}")
