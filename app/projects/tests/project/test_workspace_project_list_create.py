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

User = get_user_model()


class TestWorkspaceProjectListCreateView(APITestCase):
    """Test cases for WorkspaceProjectListCreateAPIView."""

    @classmethod
    def setUpTestData(cls):
        cls.workspace_owner = af.create_test_user(username="workspace-owner")
        cls.workspace = wf.create_test_workspace(owner=cls.workspace_owner)

        cls.admin_member = af.create_test_user(username="admin-member")
        wf.create_test_workspace_member(
            user=cls.admin_member, workspace=cls.workspace, role="admin"
        )

        cls.member = af.create_test_user(username="member")
        wf.create_test_workspace_member(user=cls.member, workspace=cls.workspace)

        cls.non_member = af.create_test_user(username="non-member")

        cls.url = reverse(
            "projects:workspace_project_list_create",
            kwargs={"workspace_id": cls.workspace.id},
        )

    def test_list_workspace_projects_as_owner(self):
        """Workspace owner lists projects in their workspace."""

        pf.create_test_project(workspace=self.workspace, owner=self.workspace_owner)

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)

    def test_list_workspace_projects_as_member(self):
        """Workspace member lists projects in their workspace."""

        self.client.force_authenticate(user=self.member)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)

    def test_list_workspace_projects_unauthenticated(self):
        """Unauthenticated user cannot list workspace projects."""

        response = self.client.get(self.url)
        self.assertEqual(
            response.status_code, status.HTTP_401_UNAUTHORIZED, response.data
        )

    def test_create_project_as_workspace_owner(self):
        """Workspace owner can create a project in their workspace."""

        data = {"title": "New project", "description": "Project description"}

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.post(self.url, data=data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.assertEqual(response.data["title"], "New project")

    def test_create_project_as_admin_member(self):
        """Workspace admin member can create a project."""

        data = {"title": "Admin project", "description": "Project description"}

        self.client.force_authenticate(user=self.admin_member)
        response = self.client.post(self.url, data=data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)

    def test_create_project_as_regular_member_forbidden(self):
        """A regular workspace member cannot create a project."""

        data = {"title": "Member project", "description": "Project description"}

        self.client.force_authenticate(user=self.member)
        response = self.client.post(self.url, data=data)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN, response.data)

    def test_create_project_non_member_forbidden(self):
        """A non-member cannot create a project in the workspace."""

        data = {"title": "Non-member project", "description": "Project description"}

        self.client.force_authenticate(user=self.non_member)
        response = self.client.post(self.url, data=data)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN, response.data)
