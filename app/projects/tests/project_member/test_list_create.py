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


class TestProjectMemberListCreateView(APITestCase):
    """Test cases for ProjectMemberListCreateAPIView."""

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
        pf.create_test_project_member(project=cls.project, user=cls.member)

        cls.non_member = af.create_test_user(username="non-member")

        cls.url = reverse(
            "projects:member_list_create",
            kwargs={"project_id": cls.project.id},
        )

    def test_list_project_members_as_owner(self):
        """Workspace owner lists project members."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)

    def test_list_project_members_as_member(self):
        """Workspace member lists project members."""

        self.client.force_authenticate(user=self.member)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)

    def test_list_project_members_unauthenticated(self):
        """Unauthenticated user cannot list project members."""

        response = self.client.get(self.url)
        self.assertEqual(
            response.status_code, status.HTTP_401_UNAUTHORIZED, response.data
        )

    def test_list_project_members_non_member_forbidden(self):
        """A non-member cannot list project members."""

        self.client.force_authenticate(user=self.non_member)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN, response.data)

    def test_add_project_member_as_owner(self):
        """Workspace owner adds a workspace member to the project."""

        new_user = af.create_test_user(username="new-project-member")
        wf.create_test_workspace_member(user=new_user, workspace=self.workspace)

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.post(self.url, data={"user_id": new_user.id})

        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.assertEqual(response.data["user"]["id"], new_user.id)

    def test_add_project_member_as_project_owner(self):
        """Workspace admin member adds a project member."""

        new_user = af.create_test_user(username="new-admin-project-member")
        wf.create_test_workspace_member(user=new_user, workspace=self.workspace)

        self.client.force_authenticate(user=self.project_owner)
        response = self.client.post(self.url, data={"user_id": new_user.id})

        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)

    def test_add_project_member_workspace_owner_forbidden(self):
        """Workspace owner cannot be added as a project member."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.post(self.url, data={"user_id": self.workspace_owner.id})

        self.assertEqual(
            response.status_code, status.HTTP_400_BAD_REQUEST, response.data
        )

    def test_add_project_member_project_owner_forbidden(self):
        """Project owner cannot be added as a project member."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.post(self.url, data={"user_id": self.workspace_owner.id})

        self.assertEqual(
            response.status_code, status.HTTP_400_BAD_REQUEST, response.data
        )

    def test_add_project_member_already_member(self):
        """Adding an already existing project member fails."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.post(self.url, data={"user_id": self.member.id})

        self.assertEqual(
            response.status_code, status.HTTP_400_BAD_REQUEST, response.data
        )

    def test_add_project_member_not_workspace_member_forbidden(self):
        """A user not in the workspace cannot be added as a project member."""

        outside_user = af.create_test_user(username="outside-user")

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.post(self.url, data={"user_id": outside_user.id})

        self.assertEqual(
            response.status_code, status.HTTP_400_BAD_REQUEST, response.data
        )
