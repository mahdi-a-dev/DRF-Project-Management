from common.factories import (
    accounts_factories as af,
)
from common.factories import (
    workspaces_factories as wf,
)
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from workspaces.models import Workspace

User = get_user_model()


class TestWorkspaceDetailView(APITestCase):
    """Test cases for WorkspaceDetail view."""

    @classmethod
    def setUpTestData(cls):
        cls.user = af.create_test_user()

        cls.workspace = wf.create_test_workspace(owner=cls.user)
        cls.url = reverse("workspaces:detail", kwargs={"pk": cls.workspace.id})

    def test_get_workspace(self):
        """Getting a user detail."""

        self.client.force_authenticate(user=self.user)
        response = self.client.get(
            self.url,
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertIn(self.workspace.title, response.data["title"])

    def test_get_workspace_unauthenticated(self):
        """Unauthenticated user cannot retrieve a workspace."""

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code, status.HTTP_401_UNAUTHORIZED, response.data
        )

    def test_get_workspace_not_member(self):
        """A user who is not owner or member gets 404."""

        other_user = af.create_test_user(username="other-user")

        self.client.force_authenticate(user=other_user)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND, response.data)

    def test_update_workspace_success(self):
        """Workspace owner can update the workspace."""

        self.client.force_authenticate(user=self.user)
        response = self.client.patch(
            self.url,
            data={"title": "updated title"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(response.data["title"], "updated title")

    def test_update_workspace_forbidden_for_member(self):
        """A workspace member cannot update the workspace."""

        other_user = af.create_test_user(username="member-user")
        wf.create_test_workspace_member(user=other_user, workspace=self.workspace)

        self.client.force_authenticate(user=other_user)
        response = self.client.patch(
            self.url,
            data={"title": "updated title"},
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN, response.data)

    def test_delete_workspace_success(self):
        """Workspace owner can delete the workspace."""

        self.client.force_authenticate(user=self.user)
        response = self.client.delete(self.url)

        self.assertEqual(
            response.status_code, status.HTTP_204_NO_CONTENT, response.data
        )
        self.assertFalse(Workspace.objects.filter(pk=self.workspace.pk).exists())

    def test_delete_workspace_forbidden_for_member(self):
        """A workspace member cannot delete the workspace."""

        other_user = af.create_test_user(username="member-user-2")
        wf.create_test_workspace_member(user=other_user, workspace=self.workspace)

        self.client.force_authenticate(user=other_user)
        response = self.client.delete(self.url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN, response.data)
