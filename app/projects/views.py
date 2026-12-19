from django.db.models.query_utils import Q
from projects.models import Project, ProjectMember
from rest_framework.permissions import IsAuthenticated
from rest_framework.generics import (
    ListCreateAPIView,
    ListAPIView,
    RetrieveUpdateDestroyAPIView,
    RetrieveDestroyAPIView
)
from projects.permissions import (
    WorkspaceProjectObjectPermission,
    CanAccessProjectMemberCollection,
    CanAccessWorkspaceProjectCollection
)

from projects.serializers import (
    ProjectMemberSerializer,
    ProjectDetailSerializer,
    ProjectListCreateSerializer
)

class ProjectListAPIView(ListAPIView):
    """List all projects for owner or member"""
    serializer_class = ProjectListCreateSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Project.objects.filter(
            Q(workspace__owner=self.request.user) |
            Q(owner=self.request.user) |
            Q(members__user=self.request.user)
        ).select_related("workspace", "owner")


class WorkspaceProjectListCreateAPIView(ListCreateAPIView):
    """List all projects or create a new project for a workspace"""
    serializer_class = ProjectListCreateSerializer
    permission_classes = [IsAuthenticated, CanAccessWorkspaceProjectCollection]

    def get_queryset(self):
        return Project.objects.filter(
            workspace_id=self.kwargs.get("workspace_id")
        ).select_related("workspace", "owner")

    def perform_create(self, serializer):
        serializer.save(
            owner=self.request.user,
            workspace_id=self.kwargs.get("workspace_id")
        )


class ProjectDetailAPIView(RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete a project"""
    serializer_class = ProjectDetailSerializer
    permission_classes = [IsAuthenticated, WorkspaceProjectObjectPermission]
    lookup_field = "pk"
    lookup_url_kwarg = "project_id"

    def get_queryset(self):
        return Project.objects.filter(
            pk=self.kwargs.get("project_id")
        ).select_related("workspace", "owner")


class ProjectMemberListCreateAPIView(ListCreateAPIView):
    """List all members or create a new member for a project"""
    serializer_class = ProjectMemberSerializer
    permission_classes = [IsAuthenticated, CanAccessProjectMemberCollection]

    def get_queryset(self):
        return ProjectMember.objects.filter(
            project_id=self.kwargs.get("project_id")
        ).select_related("project", "user")

    def perform_create(self, serializer):
        serializer.save(
            project_id=self.kwargs.get("project_id")
        )


class ProjectMemberDetailAPIView(RetrieveDestroyAPIView):
    """Retrieve or delete a project member"""
    serializer_class = ProjectMemberSerializer
    permission_classes = [IsAuthenticated, WorkspaceProjectObjectPermission]
    lookup_field = "pk"
    lookup_url_kwarg = "member_id"

    def get_queryset(self):
        return ProjectMember.objects.filter(
            project_id=self.kwargs.get("project_id")
        ).select_related("project", "user")