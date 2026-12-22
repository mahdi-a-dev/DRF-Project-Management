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


class TestWorkspaceMemberListCreateView(APITestCase):
    """Test cases for WorkspaceMemberListCreate view."""

    @classmethod
    def setUpTestData(cls):

        cls.workspace_owner = af.create_test_user(username="owner")

        cls.workspace = wf.create_test_workspace(owner=cls.workspace_owner)

        cls.user = af.create_test_user()
        cls.workspace_member = wf.create_test_workspace_member(
            user=cls.user, workspace=cls.workspace
        )

        cls.url = reverse(
            "workspaces:member-list-create", kwargs={"workspace_id": cls.workspace.id}
        )

    def test_get_workspace_members(self):
        """Listing workspace members."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.get(
            self.url,
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["user"], self.workspace_member.user_id)
        self.assertEqual(response.data[0]["workspace"], self.workspace.title)

    def test_get_workspace_members_unauthenticated(self):
        """Unauthenticated user cannot list workspace members."""

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code, status.HTTP_401_UNAUTHORIZED, response.data
        )

    def test_create_workspace_member_success(self):
        """Workspace owner can add a member to the workspace."""

        new_user = af.create_test_user(username="new-member")

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.post(
            self.url,
            data={"user": new_user.id},
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.assertEqual(new_user.id, response.data["user"])

    def test_create_workspace_member_duplicate(self):
        """Adding an already existing member fails."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.post(
            self.url,
            data={"user": self.user.id},
        )

        self.assertEqual(
            response.status_code, status.HTTP_400_BAD_REQUEST, response.data
        )

    def test_create_workspace_member_owner_cannot_be_member(self):
        """The workspace owner cannot be added as a member."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.post(
            self.url,
            data={"user": self.workspace_owner.id},
        )

        self.assertEqual(
            response.status_code, status.HTTP_400_BAD_REQUEST, response.data
        )

    def test_create_workspace_member_forbidden_for_non_owner(self):
        """A non-owner cannot add a workspace member."""

        self.client.force_authenticate(user=self.user)
        response = self.client.post(
            self.url,
            data={"user": self.user.id},
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN, response.data)
