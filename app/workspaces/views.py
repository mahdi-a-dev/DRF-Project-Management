from django.db.models import Q
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.permissions import IsAuthenticated

from workspaces.permissions import IsWorkspaceOwnerOrMember, CanAccessWorkspaceMember
from workspaces.models import Workspace, WorkspaceMember
from workspaces.serializers import WorkspaceSerializer, WorkspaceMemberSerializer


class WorkspaceListCreateAPIView(ListCreateAPIView):
    """Workspace list create view"""
    serializer_class = WorkspaceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        return Workspace.objects.filter(
            Q(owner=user) |
            Q(members__user=user)
        ).distinct().select_related("owner")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class WorkspaceDetailAPIView(RetrieveUpdateDestroyAPIView):
    """Workspace detail view"""
    serializer_class = WorkspaceSerializer
    permission_classes = [IsAuthenticated, IsWorkspaceOwnerOrMember]

    def get_queryset(self):
        user = self.request.user

        return Workspace.objects.filter(
            Q(owner=user) |
            Q(members__user=user)
        ).distinct().select_related("owner")


class WorkspaceMemberListCreateAPIView(ListCreateAPIView):
    """Workspace member list create view"""
    serializer_class = WorkspaceMemberSerializer
    permission_classes = [IsAuthenticated, CanAccessWorkspaceMember]

    def get_queryset(self):
        return WorkspaceMember.objects.filter(
            workspace_id=self.kwargs['workspace_id']
        ).select_related(
            "workspace",
            "workspace__owner",
            "user"
        )

    def perform_create(self, serializer):
        serializer.save(workspace_id=self.kwargs['workspace_id'])


class WorkspaceMemberDetailAPIView(RetrieveUpdateDestroyAPIView):
    """Workspace member detail view"""
    serializer_class = WorkspaceMemberSerializer
    permission_classes = [IsAuthenticated, IsWorkspaceOwnerOrMember]
    lookup_field = 'id'
    lookup_url_kwarg = 'member_id'

    def get_queryset(self):
        return WorkspaceMember.objects.filter(
            workspace_id=self.kwargs['workspace_id']
        ).select_related(
            "workspace",
            "workspace__owner",
            "user"
        )
