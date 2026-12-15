from rest_framework import permissions
from rest_framework.permissions import SAFE_METHODS
from projects.models import Project
from workspaces.models import Workspace, WorkspaceMember

class CanAccessProject(permissions.BasePermission):
    """Can access project permission"""
    def has_permission(self, request, view):
        # get workspace by giving query param
        workspace = Workspace.objects.filter(
            pk=view.kwargs.get("workspace_id")
        ).first()

        if not workspace:
            return False

        # check user is owner
        is_workspace_owner = workspace.owner_id == request.user.id

        if is_workspace_owner:
            return True

        # check user is member
        workspace_member = WorkspaceMember.objects.filter(
            workspace=workspace,
            user=request.user,
        ).first()

        if not workspace_member:
            return False

        if request.method in SAFE_METHODS:
            return True

        # check user is admin
        return workspace_member.role == WorkspaceMember.Role.ADMIN


class IsOwnerOrAdminOrMember(permissions.BasePermission):
    """Is workspace owner or admin or member"""
    def has_object_permission(self, request, view, obj):
        # Check obj is instance of Project or ProjectMember.
        if isinstance(obj, Project):
            project = obj

        else:
            project = obj.project

        # check user is workspace owner
        is_workspace_owner = project.workspace.owner_id == request.user.id

        if is_workspace_owner:
            return True

        # check user is member
        workspace_member = WorkspaceMember.objects.filter(
            workspace=project.workspace,
            user=request.user,
        ).first()

        if not workspace_member:
            return False

        if request.method in SAFE_METHODS:
            return True

        return workspace_member.role == WorkspaceMember.Role.ADMIN


class CanAccessProjectMember(permissions.BasePermission):
    """Can access project member permission"""
    def has_permission(self, request, view):
        project = Project.objects.filter(
            pk=view.kwargs.get("project_id")
        ).first()

        if not project:
            return False

        # check user is owner
        is_workspace_owner = project.workspace.owner_id == request.user.id

        if is_workspace_owner:
            return True

        # check user is member
        workspace_member = WorkspaceMember.objects.filter(
            workspace=project.workspace,
            user=request.user,
        ).first()

        if not workspace_member:
            return False

        if request.method in SAFE_METHODS:
            return True

        # check user is admin
        return workspace_member.role == WorkspaceMember.Role.ADMIN


# class IsOwnerOrAdmin(permissions.BasePermission):
#     def has_object_permission(self, request, view, obj):
#         # Check obj is instance of Workspace or WorkspaceMember.
#         if isinstance(obj, Project):
#             project = obj
#         else:
#             project = obj.project
#
#         # check user is workspace owner
#         is_workspace_owner = project.workspace.owner_id == request.user.id
#
#         if is_workspace_owner:
#             return True
#
#         # check user is member
#         workspace_member = WorkspaceMember.objects.filter(
#             workspace=project.workspace,
#             user=request.user,
#         ).first()
#
#         if not workspace_member:
#             return False
#
#         if request.method in SAFE_METHODS:
#             return True
#
#         return workspace_member.role == WorkspaceMember.Role.ADMIN