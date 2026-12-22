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
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from projects.models import Project

User = get_user_model()


class TestProjectDetailView(APITestCase):
    """Test cases for ProjectDetailAPIView."""

    @classmethod
    def setUpTestData(cls):
        cls.workspace_owner = af.create_test_user(username="workspace-owner")
        cls.workspace = wf.create_test_workspace(owner=cls.workspace_owner)

        cls.project_owner = af.create_test_user(username="admin-member")
        wf.create_test_workspace_member(
            user=cls.project_owner, workspace=cls.workspace, role="admin"
        )
        cls.project = pf.create_test_project(
            workspace=cls.workspace, owner=cls.project_owner
        )

        cls.member = af.create_test_user(username="member")
        wf.create_test_workspace_member(user=cls.member, workspace=cls.workspace)

        cls.non_member = af.create_test_user(username="non-member")

        cls.url = reverse("projects:detail", kwargs={"project_id": cls.project.id})

    def test_get_project_as_owner(self):
        """Workspace owner retrieves their project."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(response.data["id"], self.project.id)

    def test_get_project_as_member(self):
        """Workspace member retrieves a project in their workspace."""

        self.client.force_authenticate(user=self.member)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)

    def test_get_project_unauthenticated(self):
        """Unauthenticated user cannot retrieve a project."""

        response = self.client.get(self.url)
        self.assertEqual(
            response.status_code, status.HTTP_401_UNAUTHORIZED, response.data
        )

    def test_get_project_non_member_403(self):
        """A non-member gets 403 when retrieving a project."""

        self.client.force_authenticate(user=self.non_member)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN, response.data)

    def test_update_project_as_owner(self):
        """Workspace owner updates their project."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.patch(self.url, data={"title": "Updated project"})

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(response.data["title"], "Updated project")

    def test_update_project_as_admin_member(self):
        """Workspace admin member updates a project."""

        self.client.force_authenticate(user=self.project_owner)
        response = self.client.patch(self.url, data={"title": "Admin updated project"})

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(response.data["title"], "Admin updated project")

    def test_update_project_as_regular_member_forbidden(self):
        """A regular workspace member cannot update a project."""

        self.client.force_authenticate(user=self.member)
        response = self.client.patch(self.url, data={"title": "Member updated project"})

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN, response.data)

    def test_delete_project_as_owner(self):
        """Workspace owner deletes their project."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.delete(self.url)

        self.assertEqual(
            response.status_code, status.HTTP_204_NO_CONTENT, response.data
        )
        self.assertFalse(Project.objects.filter(pk=self.project.pk).exists())

    def test_delete_project_as_regular_member_forbidden(self):
        """A regular workspace member cannot delete a project."""

        self.client.force_authenticate(user=self.member)
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN, response.data)
