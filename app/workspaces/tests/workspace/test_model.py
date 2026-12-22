from common.factories.accounts_factories import create_test_user
from common.factories.workspaces_factories import create_test_workspace
from django.test import TestCase

from workspaces.models import Workspace


class WorkspaceModelTest(TestCase):
    """Test Workspace model."""

    @classmethod
    def setUpTestData(cls):
        cls.user = create_test_user()

        cls.workspace = create_test_workspace(owner=cls.user)

    def test_model_entry(self):
        """
        Test Workspace model data insertion/types/field attributes.
        """
        data = self.workspace

        self.assertTrue(isinstance(data, Workspace))
        self.assertEqual(str(data), data.title)
