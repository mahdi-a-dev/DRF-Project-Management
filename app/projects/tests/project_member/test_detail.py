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

from projects.models import ProjectMember

User = get_user_model()


class TestProjectMemberDetailView(APITestCase):
    """Test cases for ProjectMemberDetailAPIView."""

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
        cls.project_member = pf.create_test_project_member(
            project=cls.project, user=cls.member
        )

        cls.non_member = af.create_test_user(username="non-member")

        cls.url = reverse(
            "projects:member_detail",
            kwargs={"project_id": cls.project.id, "member_id": cls.project_member.id},
        )

    def test_get_project_member_detail_as_owner(self):
        """Workspace owner retrieves a project member detail."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(response.data["user"]["id"], self.project_member.user_id)

    def test_get_project_member_detail_as_member(self):
        """Workspace member retrieves a project member detail."""

        self.client.force_authenticate(user=self.member)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)

    def test_get_project_member_detail_unauthenticated(self):
        """Unauthenticated user cannot retrieve a project member detail."""

        response = self.client.get(self.url)
        self.assertEqual(
            response.status_code, status.HTTP_401_UNAUTHORIZED, response.data
        )

    def test_get_project_member_detail_non_member_forbidden(self):
        """A non-member cannot retrieve a project member detail."""

        self.client.force_authenticate(user=self.non_member)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN, response.data)

    def test_delete_project_member_as_owner(self):
        """Workspace owner removes a project member."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.delete(self.url)

        self.assertEqual(
            response.status_code, status.HTTP_204_NO_CONTENT, response.data
        )
        self.assertFalse(
            ProjectMember.objects.filter(pk=self.project_member.pk).exists()
        )

    def test_delete_project_member_as_admin_member(self):
        """Workspace admin member removes a project member."""

        self.client.force_authenticate(user=self.project_owner)
        response = self.client.delete(self.url)

        self.assertEqual(
            response.status_code, status.HTTP_204_NO_CONTENT, response.data
        )

    def test_delete_project_member_as_regular_member_forbidden(self):
        """A regular workspace member cannot remove a project member."""

        self.client.force_authenticate(user=self.member)
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN, response.data)
