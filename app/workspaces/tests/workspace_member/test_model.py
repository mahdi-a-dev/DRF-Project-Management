from common.factories.accounts_factories import create_test_user
from common.factories.workspaces_factories import (
    create_test_workspace,
    create_test_workspace_member,
)
from django.test import TestCase

from workspaces.models import WorkspaceMember


class WorkspaceMemberModelTest(TestCase):
    """Test the WorkspaceMember model."""

    @classmethod
    def setUpTestData(cls):
        cls.user = create_test_user()

        cls.workspace = create_test_workspace(owner=cls.user)

        other_user = create_test_user(username="other-user")
        cls.workspace_member = create_test_workspace_member(
            user=other_user, workspace=cls.workspace
        )

    def test_model_entry(self):
        """
        Test WorkspaceMember model data insertion/types/field attributes.
        """
        data = self.workspace_member

        self.assertTrue(isinstance(data, WorkspaceMember))
        self.workspace_member.refresh_from_db()
        self.assertEqual(str(data), f"{data.user_id} - {self.workspace.title}")
