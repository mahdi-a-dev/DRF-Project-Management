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


class TestTaskDetailView(APITestCase):
    """Test cases for TaskDetailAPIView."""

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

        cls.task = tf.create_test_task(
            project=cls.project,
            created_by=cls.workspace_owner,
            assigned_to=cls.workspace_owner,
        )

        cls.member_task = tf.create_test_task(
            project=cls.project,
            created_by=cls.member,
            assigned_to=cls.member,
        )

        cls.url = reverse("tasks:task_detail", kwargs={"pk": cls.task.id})
        cls.member_url = reverse("tasks:task_detail", kwargs={"pk": cls.member_task.id})

    def test_get_task_detail_as_owner(self):
        """Workspace owner can retrieve any task of their project."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(response.data["id"], self.task.id)

    def test_get_task_detail_as_assigned_member(self):
        """A project member can retrieve a task they created and are assigned to."""

        self.client.force_authenticate(user=self.member)
        response = self.client.get(self.member_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(response.data["id"], self.member_task.id)

    def test_get_task_detail_not_assigned_member(self):
        """A project member cannot retrieve a task they are not assigned to."""

        self.client.force_authenticate(user=self.member)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND, response.data)

    def test_get_task_detail_unauthenticated(self):
        """Unauthenticated user cannot retrieve a task."""

        response = self.client.get(self.url)
        self.assertEqual(
            response.status_code, status.HTTP_401_UNAUTHORIZED, response.data
        )

    def test_update_task_detail_as_assigned_member(self):
        """A project member can update a task they created and are assigned to."""

        self.client.force_authenticate(user=self.member)
        response = self.client.patch(
            self.member_url,
            data={"title": "updated member task"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(response.data["title"], "updated member task")

    def test_update_task_detail_not_assigned_member_forbidden(self):
        """A project member cannot update a task they are not assigned to."""

        self.client.force_authenticate(user=self.member)
        response = self.client.patch(
            self.url,
            data={"title": "updated member task"},
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND, response.data)

    def test_update_task_detail_as_owner(self):
        """Workspace owner can update any task of their project."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.patch(
            self.url,
            data={"title": "updated owner task"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(response.data["title"], "updated owner task")
