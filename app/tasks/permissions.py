from rest_framework.permissions import BasePermission, SAFE_METHODS
from projects.models import Project, ProjectMember


class CanAccessProjectTestsCollection(BasePermission):
    def has_permission(self, request, view):
        project = Project.objects.filter(
            id=view.kwargs.get("project_id")
        ).first()

        if not project:
            return False

        if project.workspace.owner_id == request.user.id:
            return True

        if project.owner_id == request.user.id:
            return True

        return ProjectMember.objects.filter(
            project=project,
            user=request.user,
        ).exists()


class ProjectTaskObjectPermission(BasePermission):
    def has_object_permission(self, request, view, obj):
        project = obj.project

        if project.workspace.owner_id == request.user.id:
            return True

        if project.owner_id == request.user.id:
            return True

        membership =  ProjectMember.objects.filter(
            project=project,
            user=request.user,
        ).first()

        if not membership:
            return False

        if request.method in SAFE_METHODS:
            return True

        return obj.created_by == request.user and obj.assigned_to == request.user

class TaskStatusPermission(BasePermission):
    def has_object_permission(self, request, view, obj):
        workspace = obj.project.workspace
        if obj.created_by == request.user:
            return True

        return (
            workspace.owner == request.user or
            obj.project.owner == request.user or
            obj.assigned_to == request.user
        )
