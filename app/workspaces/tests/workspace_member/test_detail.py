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

from workspaces.models import WorkspaceMember

User = get_user_model()


class TestWorkspaceMemberDetailView(APITestCase):
    """Test cases for WorkspaceMemberDetail view."""

    @classmethod
    def setUpTestData(cls):

        cls.workspace_owner = af.create_test_user(username="owner")

        cls.workspace = wf.create_test_workspace(owner=cls.workspace_owner)

        cls.user = af.create_test_user()
        cls.workspace_member = wf.create_test_workspace_member(
            user=cls.user, workspace=cls.workspace
        )

        cls.url = reverse(
            "workspaces:member-detail",
            kwargs={
                "workspace_id": cls.workspace.id,
                "member_id": cls.workspace_member.id,
            },
        )

    def test_get_workspace_member_detail(self):
        """Retrieving a workspace member detail."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(response.data["user"], self.workspace_member.user_id)
        self.assertEqual(response.data["workspace"], self.workspace.title)

    def test_get_workspace_member_detail_as_member(self):
        """A workspace member can retrieve their own membership detail."""

        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(response.data["user"], self.workspace_member.user_id)

    def test_get_workspace_member_detail_unauthenticated(self):
        """Unauthenticated user cannot retrieve a workspace member detail."""

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code, status.HTTP_401_UNAUTHORIZED, response.data
        )

    def test_update_workspace_member_success(self):
        """Workspace owner can update a member's role."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.patch(
            self.url,
            data={"role": "admin"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(response.data["role"], "admin")

    def test_update_workspace_member_forbidden_for_member(self):
        """A workspace member cannot update another member's role."""

        self.client.force_authenticate(user=self.user)
        response = self.client.patch(
            self.url,
            data={"role": "admin"},
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN, response.data)

    def test_delete_workspace_member_success(self):
        """Workspace owner can remove a member."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.delete(self.url)

        self.assertEqual(
            response.status_code, status.HTTP_204_NO_CONTENT, response.data
        )
        self.assertFalse(
            WorkspaceMember.objects.filter(pk=self.workspace_member.pk).exists()
        )

    def test_delete_workspace_member_forbidden_for_member(self):
        """A workspace member cannot remove another member."""

        self.client.force_authenticate(user=self.user)
        response = self.client.delete(self.url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN, response.data)
