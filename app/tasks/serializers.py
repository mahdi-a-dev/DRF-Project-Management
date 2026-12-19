from rest_framework import serializers

from projects.models import Project, ProjectMember
from tasks.services import can_transition
from tasks.models import Task
from common import serializers as common_serializers
from django.contrib.auth import get_user_model

User = get_user_model()


class TaskListCreateSerializer(serializers.ModelSerializer):
    """Serializer for listing and creating tasks"""
    project = common_serializers.ProjectSummarySerializer(read_only=True)
    created_by = common_serializers.UserSummarySerializer(read_only=True)
    assigned_to = common_serializers.UserSummarySerializer(read_only=True)

    assigned_id = serializers.PrimaryKeyRelatedField(
        source='assigned_to',
        queryset=User.objects.all(),
        required=True,
        write_only=True
    )

    class Meta:
        model = Task
        fields = "__all__"
        read_only_fields = ("id", "project", "created_by", "created_at", "updated_at")

    def validate_assigned_id(self, assigned_to):
        request = self.context.get("request")
        project = Project.objects.get(pk=self.context["view"].kwargs["project_id"])

        if not (assigned := ProjectMember.objects.filter(project=project, user=assigned_to).first()):
            raise serializers.ValidationError("Assigned user must be member of project")

        if project.workspace.owner_id == request.user.id:
            return assigned_to

        if project.owner_id ==request.user.id:
            return assigned_to

        project_member = ProjectMember.objects.filter(project=project, user=request.user).first()

        if project_member.id != assigned.id:
            raise serializers.ValidationError("You cannot assign task to other user")

        return assigned_to


class TaskDetailSerializer(serializers.ModelSerializer):
    """Task detail serializer"""
    project = common_serializers.ProjectSummarySerializer(read_only=True)
    created_by = common_serializers.UserSummarySerializer(read_only=True)
    assigned_to = common_serializers.UserSummarySerializer(read_only=True)

    assigned_id = serializers.PrimaryKeyRelatedField(
        source='assigned_to',
        queryset=User.objects.all(),
        required=True,
        write_only=True
    )

    class Meta:
        model = Task
        fields = "__all__"
        read_only_fields = ("id", "project", "status", "created_by", "created_at", "updated_at")

    def validate_assigned_id(self, assigned_to):
        request = self.context.get("request")
        project = self.instance.project

        if not (assigned := ProjectMember.objects.filter(project=project, user=assigned_to).first()):
            raise serializers.ValidationError("Assigned user must be member of project")

        if project.workspace.owner_id == request.user.id:
            return assigned_to

        if project.owner_id ==request.user.id:
            return assigned_to

        project_member = ProjectMember.objects.filter(project=project, user=request.user).first()

        if project_member.id != assigned.id:
            raise serializers.ValidationError("You cannot assign task to other user")

        return assigned_to


class TaskStatusSerializer(serializers.ModelSerializer):
    """Task status serializer"""
    created_by = common_serializers.UserSummarySerializer(read_only=True)

    class Meta:
        model = Task
        fields = ("id", "status", "created_by", "due_date", "updated_at")
        read_only_fields = ("id", "created_by", "due_date", "updated_at")
        extra_kwargs = {"status": {"required": True}}


    def validate_status(self, status):
        if not can_transition(self.instance, status):
            raise serializers.ValidationError(
                "Invalid status transition."
            )

        return status