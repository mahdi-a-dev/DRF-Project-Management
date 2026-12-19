from django.db.models.query_utils import Q
from rest_framework.generics import ListCreateAPIView, ListAPIView, RetrieveUpdateDestroyAPIView, UpdateAPIView, \
    RetrieveUpdateAPIView
from rest_framework.permissions import IsAuthenticated
from tasks.models import Task
from tasks.permissions import TaskStatusPermission, CanAccessProjectTestsCollection, ProjectTaskObjectPermission
from tasks.serializers import TaskListCreateSerializer, TaskStatusSerializer


class TaskListAPIView(ListAPIView):
    serializer_class = TaskListCreateSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Task.objects.filter(
            assigned_to=self.request.user
        ).select_related("project", "created_by", "assigned_to")

class ProjectTaskListCreateAPIView(ListCreateAPIView):
    serializer_class = TaskListCreateSerializer
    permission_classes = [IsAuthenticated, CanAccessProjectTestsCollection]

    def get_queryset(self):
        return Task.objects.filter(
            project_id=self.kwargs["project_id"]
        ).select_related("project", "created_by", "assigned_to")

    def perform_create(self, serializer):
        serializer.save(
            created_by=self.request.user,
            project_id=self.kwargs["project_id"]
        )


class TaskDetailAPIView(RetrieveUpdateAPIView):
    serializer_class = TaskListCreateSerializer
    permission_classes = [IsAuthenticated, ProjectTaskObjectPermission]

    def get_queryset(self):
        return Task.objects.all()


class ChangeStatusAPIView(UpdateAPIView):
    serializer_class = TaskStatusSerializer
    permission_classes = [IsAuthenticated, TaskStatusPermission]

    def get_queryset(self):
        user = self.request.user

        return Task.objects.filter(
            Q(project__workspace__owner=user) |
            Q(created_by=user) |
            Q(assigned_to=user)
        )