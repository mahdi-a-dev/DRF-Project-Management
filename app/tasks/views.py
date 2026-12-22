from tasks.models import Task
from django.db.models.query_utils import Q
from rest_framework.permissions import IsAuthenticated
from tasks.serializers import TaskListCreateSerializer, TaskStatusSerializer, TaskDetailSerializer
from rest_framework.generics import ListCreateAPIView, ListAPIView, UpdateAPIView, RetrieveUpdateAPIView
from tasks.permissions import TaskStatusPermission, CanAccessProjectTasksCollection, ProjectTaskObjectPermission


class TaskListAPIView(ListAPIView):
    """
    List tasks assigned to the current user.
    Only tasks belonging to projects the user has access to are returned.
    """
    serializer_class = TaskListCreateSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        return Task.objects.filter(
            project__members__user_id=user.pk,
            assigned_to=user.pk
        ).select_related(
            "project",
            "project__workspace",
            "project__owner",
            "created_by",
            "assigned_to"
        )


class ProjectTaskListCreateAPIView(ListCreateAPIView):
    """
    List or create tasks inside a project.
    Project members can create tasks only for themselves.
    """
    serializer_class = TaskListCreateSerializer
    permission_classes = [IsAuthenticated, CanAccessProjectTasksCollection]

    def get_queryset(self):
        return Task.objects.filter(
            project_id=self.kwargs["project_id"]
        ).select_related(
            "project",
            "project__workspace",
            "project__owner",
            "created_by",
            "assigned_to"
        )

    def perform_create(self, serializer):
        serializer.save(
            created_by=self.request.user,
            project_id=self.kwargs["project_id"]
        )


class TaskDetailAPIView(RetrieveUpdateAPIView):
    """
    Retrieve or update task details.
    Task status is excluded from this endpoint.
    """
    serializer_class = TaskDetailSerializer
    permission_classes = [IsAuthenticated, ProjectTaskObjectPermission]

    def get_queryset(self):
        user = self.request.user

        return Task.objects.filter(
            Q(project__workspace__owner_id=user.pk) |
            Q(project__owner_id=user.pk) |
            Q(
                project__members__user_id=user.pk,
                assigned_to_id=user.pk
            )
        ).select_related(
            "project",
            "project__workspace",
            "project__owner",
            "created_by",
            "assigned_to"
        )


class ChangeStatusAPIView(UpdateAPIView):
    """
    Change the status of a task.
    All access restrictions are applied through both the queryset and the object permission.
    """
    serializer_class = TaskStatusSerializer
    permission_classes = [IsAuthenticated, TaskStatusPermission]

    def get_queryset(self):
        user = self.request.user

        return Task.objects.filter(
            Q(project__workspace__owner_id=user.pk) |
            Q(project__owner_id=user.pk) |
            Q(
                project__members__user_id=user.pk,
                assigned_to_id=user.pk
            )
        ).select_related(
            "project",
            "project__workspace",
            "project__owner",
            "created_by",
            "assigned_to"
        )