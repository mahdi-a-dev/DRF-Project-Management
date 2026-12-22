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


class TestTaskListView(APITestCase):
    """Test cases for TaskListAPIView."""

    @classmethod
    def setUpTestData(cls):
        cls.url = reverse("tasks:list")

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
            assigned_to=cls.member,
        )

    def test_list_my_tasks(self):
        """A user only sees tasks assigned to them in projects they belong to."""

        self.client.force_authenticate(user=self.member)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.task.id)

    def test_list_tasks_unauthenticated(self):
        """Unauthenticated user cannot list tasks."""

        response = self.client.get(self.url)
        self.assertEqual(
            response.status_code, status.HTTP_401_UNAUTHORIZED, response.data
        )
