from rest_framework.permissions import BasePermission, SAFE_METHODS
from workspaces.models import Workspace, WorkspaceMember


class IsWorkspaceOwnerOrMember(BasePermission):
    """Checks user has permission to access workspace"""

    def has_object_permission(self, request, view, obj):
        # Check obj is instance of Workspace or WorkspaceMember.
        if isinstance(obj, Workspace):
            workspace = obj
        else:
            workspace = obj.workspace

        # check user is owner
        is_owner = workspace.owner_id == request.user.id

        # check user is member
        is_member = WorkspaceMember.objects.filter(
            workspace=workspace,
            user=request.user,
        ).exists()

        if request.method in SAFE_METHODS:
            return is_owner or is_member

        return is_owner


class CanAccessWorkspaceMember(BasePermission):
    """Checks user has permission to access workspace member"""

    def has_permission(self, request, view):
        # get workspace by giving query param
        workspace = Workspace.objects.filter(
            pk=view.kwargs.get("workspace_id")
        ).first()

        if not workspace:
            return False

        # check user is owner
        is_owner = workspace.owner_id == request.user.id

        # check user is member
        is_member = WorkspaceMember.objects.filter(
            workspace=workspace,
            user=request.user,
        ).exists()

        if request.method in SAFE_METHODS:
            return is_owner or is_member

        return is_owner
