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


class TestProjectListView(APITestCase):
    """Test cases for ProjectListAPIView."""

    @classmethod
    def setUpTestData(cls):
        cls.url = reverse("projects:list")

        cls.workspace_owner = af.create_test_user(username="workspace-owner")
        cls.workspace = wf.create_test_workspace(owner=cls.workspace_owner)
        cls.project = pf.create_test_project(
            workspace=cls.workspace, owner=cls.workspace_owner
        )

        cls.member = af.create_test_user(username="member")
        cls.workspace_member = wf.create_test_workspace_member(
            workspace=cls.workspace, user=cls.member
        )

        pf.create_test_project_member(project=cls.project, user=cls.member)

        cls.non_member = af.create_test_user(username="non-member")

    def test_list_projects_as_owner(self):
        """Workspace owner sees projects they own."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.project.id)

    def test_list_projects_as_member(self):
        """Project member sees projects they belong to."""

        self.client.force_authenticate(user=self.member)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.project.id)

    def test_list_projects_unauthenticated(self):
        """Unauthenticated user cannot list projects."""

        response = self.client.get(self.url)
        self.assertEqual(
            response.status_code, status.HTTP_401_UNAUTHORIZED, response.data
        )

    def test_list_projects_non_member_sees_none(self):
        """A non-member sees no projects."""

        self.client.force_authenticate(user=self.non_member)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(len(response.data), 0)
