from common.factories import (
    accounts_factories as af,
)
from common.factories import (
    projects_factories as pf,
)
from common.factories import (
    tasks_factories as tf,
)
from common.factories import (
    workspaces_factories as wf,
)
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class TestProjectTaskListCreateView(APITestCase):
    """Test cases for ProjectTaskListCreateAPIView."""

    @classmethod
    def setUpTestData(cls):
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

        cls.task = tf.create_test_task(
            project=cls.project,
            created_by=cls.workspace_owner,
            assigned_to=cls.workspace_owner,
        )

        cls.url = reverse(
            "tasks:project_task_list_create",
            kwargs={"project_id": cls.project.id},
        )

    def test_list_project_tasks_as_owner(self):
        """Workspace owner can list tasks of their project."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.task.id)

    def test_list_project_tasks_as_member(self):
        """Project member can list tasks of their project."""

        self.client.force_authenticate(user=self.member)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)

    def test_list_project_tasks_unauthenticated(self):
        """Unauthenticated user cannot list project tasks."""

        response = self.client.get(self.url)
        self.assertEqual(
            response.status_code, status.HTTP_401_UNAUTHORIZED, response.data
        )

    def test_list_project_tasks_non_member_forbidden(self):
        """A user who is not a project member cannot list project tasks."""

        self.client.force_authenticate(user=self.non_member)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN, response.data)

    def test_create_task_owner_assigns_to_self(self):
        """Workspace owner can create a task assigned to themselves."""

        data = {
            "title": "New task",
            "description": "Task description",
            "assigned_id": self.workspace_owner.id,
        }

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.post(self.url, data=data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.assertEqual(response.data["title"], "New task")
        self.assertEqual(response.data["assigned_to"]["id"], self.workspace_owner.id)

    def test_create_task_owner_assigns_to_member(self):
        """Workspace owner can create a task assigned to a project member."""

        data = {
            "title": "Member task",
            "description": "Task description",
            "assigned_id": self.member.id,
        }

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.post(self.url, data=data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.assertEqual(response.data["assigned_to"]["id"], self.member.id)

    def test_create_task_owner_assigns_to_non_member(self):
        """Workspace owner cannot assign a task to a non project member."""

        data = {
            "title": "New task",
            "description": "Task description",
            "assigned_id": self.non_member.id,
        }

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.post(self.url, data=data)

        self.assertEqual(
            response.status_code, status.HTTP_400_BAD_REQUEST, response.data
        )

    def test_create_task_member_assigns_to_self(self):
        """Project member can create a task assigned to themselves."""

        data = {
            "title": "Member own task",
            "description": "Task description",
            "assigned_id": self.member.id,
        }

        self.client.force_authenticate(user=self.member)
        response = self.client.post(self.url, data=data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.assertEqual(response.data["assigned_to"]["id"], self.member.id)

    def test_create_task_missing_assigned_id(self):
        """Creating a task without assigned_id fails."""

        data = {
            "title": "New task",
            "description": "Task description",
        }

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.post(self.url, data=data)

        self.assertEqual(
            response.status_code, status.HTTP_400_BAD_REQUEST, response.data
        )
