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

User = get_user_model()


class TestWorkspaceListCreateView(APITestCase):
    """Test cases for WorkspaceListCreate view."""

    @classmethod
    def setUpTestData(cls):
        cls.url = reverse("workspaces:list-create")

        cls.user = af.create_test_user()

    def test_get_workspaces(self):
        """Getting a user detail."""

        workspace = wf.create_test_workspace(owner=self.user)

        self.client.force_authenticate(user=self.user)
        response = self.client.get(
            self.url,
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertIn(workspace.title, response.data[0]["title"])

    def test_create_workspace(self):
        """Creating a workspace."""

        data = {
            "owner": self.user.id,
            "title": "test workspace",
            "description": "test workspace",
        }

        self.client.force_authenticate(user=self.user)
        response = self.client.post(
            self.url,
            data=data,
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.assertIn(data["title"], response.data["title"])

    def test_get_workspaces_only_visible_to_owner_or_member(self):
        """A user only sees workspaces they own or are a member of."""

        workspace = wf.create_test_workspace(owner=self.user, title="my workspace")

        other_user = af.create_test_user(username="other-user")
        wf.create_test_workspace(owner=other_user, title="other workspace")

        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        titles = [item["title"] for item in response.data]
        self.assertIn(workspace.title, titles)
        self.assertNotIn("other workspace", titles)

    def test_create_workspace_unauthenticated(self):
        """Unauthenticated user cannot create a workspace."""

        data = {
            "owner": self.user.id,
            "title": "test workspace",
            "description": "test workspace",
        }

        response = self.client.post(
            self.url,
            data=data,
        )

        self.assertEqual(
            response.status_code, status.HTTP_401_UNAUTHORIZED, response.data
        )
