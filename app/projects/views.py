from django.db.models.query_utils import Q
from rest_framework.permissions import IsAuthenticated
from rest_framework.generics import ListCreateAPIView, ListAPIView, RetrieveUpdateDestroyAPIView

from projects.models import Project, ProjectMember
from projects.permissions import IsOwnerOrAdminOrMember, CanAccessProjectMember, CanAccessProject
from projects.serializers import ProjectSerializer, ProjectMemberSerializer


class ProjectListAPIView(ListAPIView):
    """List all projects for owner or member"""
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Project.objects.filter(
            Q(owner=self.request.user) |
            Q(members__user=self.request.user)
        )


class ProjectDetailAPIView(RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete an project"""
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrAdminOrMember]

    def get_queryset(self):
        return Project.objects.filter(
            pk=self.kwargs.get("pk")
        )


class WorkspaceProjectListCreateAPIView(ListCreateAPIView):
    """List all projects or create a new project for a workspace"""
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated, CanAccessProject]

    def get_queryset(self):
        return Project.objects.filter(
            workspace_id=self.kwargs.get("workspace_id")
        )

    def perform_create(self, serializer):
        serializer.save(
            owner=self.request.user,
            workspace_id=self.kwargs.get("workspace_id")
        )


class ProjectMemberListCreateAPIView(ListCreateAPIView):
    """List all members or create a new member for a project"""
    serializer_class = ProjectMemberSerializer
    permission_classes = [IsAuthenticated, CanAccessProjectMember]

    def get_queryset(self):
        return ProjectMember.objects.filter(
            project_id=self.kwargs.get("project_id")
        )

    def perform_create(self, serializer):
        serializer.save(
            project_id=self.kwargs.get("project_id")
        )


class ProjectMemberDetailAPIView(RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete an project member"""
    serializer_class = ProjectMemberSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrAdminOrMember]
    lookup_field = "pk"
    lookup_url_kwarg = "member_id"

    def get_queryset(self):
        return ProjectMember.objects.filter(
            project_id=self.kwargs.get("pk")
        )