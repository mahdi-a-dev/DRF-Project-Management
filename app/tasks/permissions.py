from rest_framework.permissions import BasePermission, SAFE_METHODS
from projects.models import Project, ProjectMember


def is_project_manager(user, project):
    """Check whether user is workspace owner of the project owner"""
    return (
        project.workspace.owner_id == user.pk
        or project.owner_id == user.id
    )

def is_project_member(user, project):
    """Check user is an member of the project"""
    return ProjectMember.objects.filter(
        project=project,
        user=user,
    ).exists()


class CanAccessProjectTasksCollection(BasePermission):
    """
    Permission for the project task collection

    GET, POST:
        Workspace owner, project owner and project member.
    """
    def has_permission(self, request, view):
        project = Project.objects.select_related(
            'workspace',
        ).filter(
            pk=view.kwargs.get("project_id")
        ).first()

        if not project:
            return False

        user = request.user

        if is_project_manager(user, project):
            return True

        return is_project_member(user, project)


class ProjectTaskObjectPermission(BasePermission):
    """
    Permission for retrieving and updating a single task.
    """
    def has_object_permission(self, request, view, obj):
        project = obj.project
        user = request.user

        if is_project_manager(user, project):
            return True

        if not is_project_member(user, project):
            return False

        if request.method in SAFE_METHODS:
            return True

        return (
            obj.created_by_id == user.pk
            and obj.assigned_to_id == user.pk
        )

class TaskStatusPermission(BasePermission):
    """
    Permission for the task status.

    Workspace owner and project owner can change any task status.

    Project members:
        Can change status only for tasks assigned to themselves.
    """
    def has_object_permission(self, request, view, obj):
        project = obj.project
        user = request.user

        if is_project_manager(user, project):
            return True

        return (
            is_project_member(user, project)
            and obj.assigned_to_id == user.pk
        )
