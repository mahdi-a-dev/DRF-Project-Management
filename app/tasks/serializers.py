from common import serializers as common_serializers
from django.contrib.auth import get_user_model
from projects.models import Project, ProjectMember
from rest_framework import serializers

from tasks.models import Task
from tasks.services import can_transition

User = get_user_model()


def task_assignment(request, project, assigned_to):
    """
    A helper method for assigning a task to other users or to the user themselves.

    If the user is the owner of the workspace or project,
    they can assign the task to themselves or to other project members.
    If the user is a member of the project, they can only assign the task to themselves.

    Args:
        request (HttpRequest):
        project (Project):
        assigned_to (User):

    Returns:
        assigned_to (User):
    """
    is_manager = (
        request.user.id == project.workspace.owner_id
        or request.user.id == project.owner_id
    )

    is_assignee_member = ProjectMember.objects.filter(
        project=project, user=assigned_to
    ).exists()

    is_self_assignment = assigned_to.id == request.user.id

    if is_self_assignment:
        # Managers and project members may assign a task to themselves.
        if is_manager or is_assignee_member:
            return assigned_to
    elif is_manager and is_assignee_member:
        # Managers may assign a task to another project member.
        return assigned_to

    raise serializers.ValidationError(
        "Assigned user must be a project member or yourself."
    )


class TaskListCreateSerializer(serializers.ModelSerializer):
    """Serializer for listing and creating tasks"""

    project = common_serializers.ProjectSummarySerializer(read_only=True)
    created_by = common_serializers.UserSummarySerializer(read_only=True)
    assigned_to = common_serializers.UserSummarySerializer(read_only=True)

    assigned_id = serializers.PrimaryKeyRelatedField(
        source="assigned_to",
        queryset=User.objects.all(),
        required=True,
        write_only=True,
    )

    class Meta:
        model = Task
        fields = (
            "id",
            "project",
            "title",
            "description",
            "status",
            "created_by",
            "assigned_to",
            "assigned_id",
            "due_date",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "project",
            "status",
            "created_by",
            "assigned_to",
            "created_at",
            "updated_at",
        )

    def validate_assigned_id(self, assigned_to):
        project_id = self.context["view"].kwargs["project_id"]
        project = Project.objects.filter(pk=project_id).first()

        return task_assignment(self.context["request"], project, assigned_to)


class TaskDetailSerializer(serializers.ModelSerializer):
    """Task detail serializer"""

    project = common_serializers.ProjectSummarySerializer(read_only=True)
    created_by = common_serializers.UserSummarySerializer(read_only=True)
    assigned_to = common_serializers.UserSummarySerializer(read_only=True)

    assigned_id = serializers.PrimaryKeyRelatedField(
        source="assigned_to",
        queryset=User.objects.all(),
        required=True,
        write_only=True,
    )

    class Meta:
        model = Task
        fields = (
            "id",
            "project",
            "title",
            "description",
            "status",
            "created_by",
            "assigned_to",
            "assigned_id",
            "due_date",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "project",
            "status",
            "created_by",
            "assigned_to",
            "created_at",
            "updated_at",
        )

    def validate_assigned_id(self, assigned_to):
        project = self.instance.project

        return task_assignment(self.context["request"], project, assigned_to)


class TaskStatusSerializer(serializers.ModelSerializer):
    """Serializer dedicated to changing task status"""

    created_by = common_serializers.UserSummarySerializer(read_only=True)

    class Meta:
        model = Task
        fields = ("id", "status", "created_by", "due_date", "updated_at")
        read_only_fields = ("id", "created_by", "due_date", "updated_at")
        extra_kwargs = {"status": {"required": True}}

    def validate_status(self, status):
        if not can_transition(self.instance, status):
            raise serializers.ValidationError("Invalid status transition.")

        return status
