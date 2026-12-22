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

from tasks.models import Task

User = get_user_model()


class TestChangeStatusView(APITestCase):
    """Test cases for ChangeStatusAPIView."""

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
            status=Task.Status.TODO,
        )

        cls.assigned_task = tf.create_test_task(
            project=cls.project,
            created_by=cls.workspace_owner,
            assigned_to=cls.member,
            status=Task.Status.TODO,
        )

        cls.url = reverse("tasks:change_status", kwargs={"pk": cls.task.id})
        cls.assigned_url = reverse(
            "tasks:change_status", kwargs={"pk": cls.assigned_task.id}
        )

    def test_change_status_owner_success(self):
        """Workspace owner can change the status of any task."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.patch(
            self.url,
            data={"status": Task.Status.IN_PROGRESS},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(response.data["status"], Task.Status.IN_PROGRESS)

    def test_change_status_invalid_transition(self):
        """An invalid status transition fails."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.patch(
            self.url,
            data={"status": Task.Status.DONE},
        )

        self.assertEqual(
            response.status_code, status.HTTP_400_BAD_REQUEST, response.data
        )

    def test_change_status_same_status(self):
        """Setting the same status succeeds."""

        self.client.force_authenticate(user=self.workspace_owner)
        response = self.client.patch(
            self.url,
            data={"status": Task.Status.TODO},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)

    def test_change_status_member_assigned_success(self):
        """A project member can change the status of a task assigned to them."""

        self.client.force_authenticate(user=self.member)
        response = self.client.patch(
            self.assigned_url,
            data={"status": Task.Status.IN_PROGRESS},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(response.data["status"], Task.Status.IN_PROGRESS)

    def test_change_status_member_not_assigned(self):
        """A project member cannot change the status of a task not assigned to them."""

        self.client.force_authenticate(user=self.member)
        response = self.client.patch(
            self.url,
            data={"status": Task.Status.IN_PROGRESS},
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND, response.data)

    def test_change_status_unauthenticated(self):
        """Unauthenticated user cannot change a task status."""

        response = self.client.patch(
            self.url,
            data={"status": Task.Status.IN_PROGRESS},
        )

        self.assertEqual(
            response.status_code, status.HTTP_401_UNAUTHORIZED, response.data
        )
