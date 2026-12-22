from rest_framework import permissions
from rest_framework.permissions import SAFE_METHODS
from projects.models import Project, ProjectMember
from workspaces.models import Workspace, WorkspaceMember

def has_workspace_access(request, workspace, project=None, is_creating_project=False):
    """
    Helper method for determining access permissions for projects and project members.
    Allows Workspace owners and members to list projects and project members.
    Only Workspace owners and project owner can create, update, or delete a project or a project member.
    To add a project to workspace, the individual must hold the Admin role.

    Args:
        request (HttpRequest):
        workspace: Workspace
        project: Project
        is_creating_project: bool

    Returns:
        bool
    """
    if workspace.owner_id == request.user.id:
        return True

    membership = WorkspaceMember.objects.filter(
        workspace=workspace,
        user=request.user
    ).first()

    if not membership:
        return False

    if request.method in SAFE_METHODS:
        return True

    if is_creating_project:
        return membership.role == WorkspaceMember.Role.ADMIN
    else:
        return project.owner_id == request.user.id

class CanAccessWorkspaceProjectCollection(permissions.BasePermission):
    """
    Allows workspace owners and members to list projects.
    Only workspace owners and project admin can create projects.
    """
    def has_permission(self, request, view):
        # get workspace by giving url param
        workspace = Workspace.objects.filter(
            pk=view.kwargs.get("workspace_id")
        ).first()

        if not workspace:
            return False

        return has_workspace_access(request, workspace, is_creating_project=True)


class CanAccessProjectMemberCollection(permissions.BasePermission):
    """
    Allows workspace owners and members to list project members.
    Only workspace owners and project admin can add project members.
    """
    def has_permission(self, request, view):
        project = Project.objects.filter(
            pk=view.kwargs.get("project_id")
        ).first()

        if not project:
            return False

        return has_workspace_access(request, project.workspace, project=project)


class WorkspaceProjectObjectPermission(permissions.BasePermission):
    """
    Allows workspace owners and members to retrieve project and project members.
    Only workspace owners and project owner can update or delete them.
    """
    def has_object_permission(self, request, view, obj):
        # Check obj is instance of Project or ProjectMember.
        if isinstance(obj, Project):
            project = obj

        elif isinstance(obj, ProjectMember):
            project = obj.project

        else:
            return False

        return has_workspace_access(request, project.workspace, project=project)