from rest_framework import serializers

from projects.models import Project, ProjectMember
from workspaces.models import WorkspaceMember, Workspace


class ProjectDetailSerializer(serializers.ModelSerializer):
    """Project detail serializer"""
    class Meta:
        model = Project
        fields = ('id', 'title', 'description', "workspace", "owner", 'created_at', "updated_at")
        read_only_fields = ('id', "workspace", 'created_at')

    def validate(self, attrs):
        owner = attrs.get("owner")
        project = Project.objects.filter(
            pk=self.context["view"].kwargs["project_id"]).first()

        if owner.id == project.workspace.owner_id:
            return attrs

        admin_member = WorkspaceMember.objects.filter(
                workspace=project.workspace,
                user_id=owner.id,
                role=WorkspaceMember.Role.ADMIN
        ).exists()

        if not admin_member:
            raise serializers.ValidationError({"owner": "Owner must be Admin member or owner of the workspace"})

        return attrs

class ProjectListCreateSerializer(serializers.ModelSerializer):
    """Project list, create serializer"""
    class Meta:
        model = Project
        fields = ('id', 'title', 'description', "workspace", "owner", 'created_at', "updated_at")
        read_only_fields = ('id', "workspace", "owner", 'created_at')

    def validate(self, attrs):
        owner = self.context["view"].kwargs["request"].user

        workspace = Workspace.objects.filter(
            pk=self.context["view"].kwargs["workspace_id"]
        )

        if owner.id == workspace.owner_id:
            return attrs

        admin_member = WorkspaceMember.objects.filter(
                workspace=workspace,
                user_id=owner.id,
                role=WorkspaceMember.Role.ADMIN
        ).exists()

        if not admin_member:
            raise serializers.ValidationError({"owner": "Owner must be Admin member or owner of the workspace"})

        return attrs


class ProjectMemberSerializer(serializers.ModelSerializer):
    """Project member serializer"""
    class Meta:
        model = ProjectMember
        fields = ("id", "project", "user", "joined_at")
        read_only_fields = ("id", "project", "joined_at")

    def validate(self, attrs):
        user = attrs.get("user")

        project_id = self.context["view"].kwargs["project_id"]

        project = Project.objects.filter(id=project_id).first()

        workspace = project.workspace

        if workspace.owner == user:
            raise serializers.ValidationError({"user": "owner of workspace cannot be a member."})

        if not WorkspaceMember.objects.filter(workspace=workspace, user=user).exists():
            raise serializers.ValidationError({"user": "user does not exist in workspace."})

        if project.owner == user:
            raise serializers.ValidationError({"user": "owner of project cannot be a member."})

        if ProjectMember.objects.filter(project=project, user=user).exists():
            raise serializers.ValidationError({"user": "user already exists in workspace."})

        return attrs
