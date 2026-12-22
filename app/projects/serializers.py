from common import serializers as common_serializers
from django.contrib.auth import get_user_model
from rest_framework import serializers
from workspaces.models import Workspace, WorkspaceMember

from projects.models import Project, ProjectMember

User = get_user_model()


class ProjectListCreateSerializer(serializers.ModelSerializer):
    """Serializer for listing and creating projects."""

    workspace = common_serializers.WorkspaceSummarySerializer(read_only=True)
    owner = common_serializers.UserSummarySerializer(read_only=True)

    class Meta:
        model = Project
        fields = (
            "id",
            "title",
            "description",
            "workspace",
            "owner",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "workspace", "owner", "created_at", "updated_at")

    def validate(self, attrs):
        request = self.context["request"]
        workspace_id = self.context["view"].kwargs["workspace_id"]

        workspace = Workspace.objects.filter(id=workspace_id).first()

        if workspace is None:
            raise serializers.ValidationError(
                {"workspace": "Workspace id does not exist."}
            )

        owner = request.user

        if owner.pk == workspace.owner_id:
            return attrs

        is_admin = WorkspaceMember.objects.filter(
            workspace=workspace, user_id=owner.id, role=WorkspaceMember.Role.ADMIN
        ).exists()

        if not is_admin:
            raise serializers.ValidationError(
                {
                    "owner": "Owner must be Admin member or owner of the workspace member to create a project."
                }
            )

        return attrs


class ProjectDetailSerializer(serializers.ModelSerializer):
    """Serializer for retrieving and updating a project"""

    workspace = common_serializers.WorkspaceSummarySerializer(read_only=True)
    owner = common_serializers.UserSummarySerializer(read_only=True)
    owner_id = serializers.PrimaryKeyRelatedField(
        source="owner", queryset=User.objects.all(), required=False, write_only=True
    )

    class Meta:
        model = Project
        fields = (
            "id",
            "title",
            "description",
            "workspace",
            "owner",
            "owner_id",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "workspace", "owner", "created_at", "updated_at")

    def validate_owner_id(self, owner):
        workspace = self.instance.workspace

        if owner.pk == workspace.owner_id:
            return owner

        is_admin = WorkspaceMember.objects.filter(
            workspace=workspace, user_id=owner.id, role=WorkspaceMember.Role.ADMIN
        ).exists()

        if not is_admin:
            raise serializers.ValidationError(
                "Project owner must be the workspace owner or an admin member."
            )

        return owner


class ProjectMemberSerializer(serializers.ModelSerializer):
    """Project member serializer"""

    project = common_serializers.ProjectSummarySerializer(read_only=True)
    user = common_serializers.UserSummarySerializer(read_only=True)

    user_id = serializers.PrimaryKeyRelatedField(
        source="user", queryset=User.objects.all(), required=False, write_only=True
    )

    class Meta:
        model = ProjectMember
        fields = ("id", "project", "user", "user_id", "joined_at")
        read_only_fields = ("id", "user", "project", "joined_at")

    def validate(self, attrs):
        user = attrs.get("user", self.instance)

        project_id = self.context["view"].kwargs.get("project_id")
        project = Project.objects.filter(pk=project_id).first()
        if project is None:
            raise serializers.ValidationError({"project": "Project does not exist."})

        workspace = project.workspace

        if workspace.owner == user:
            raise serializers.ValidationError(
                {"user": "owner of workspace cannot be a member."}
            )

        if not WorkspaceMember.objects.filter(workspace=workspace, user=user).exists():
            raise serializers.ValidationError(
                {"user": "user does not exist in workspace."}
            )

        if project.owner == user:
            raise serializers.ValidationError(
                {"user": "owner of project cannot be a member."}
            )

        if ProjectMember.objects.filter(project=project, user=user).exists():
            raise serializers.ValidationError(
                {"user": "user is already a member of this project."}
            )

        return attrs
