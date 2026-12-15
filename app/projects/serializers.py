from rest_framework import serializers

from projects.models import Project, ProjectMember
from workspaces.models import WorkspaceMember


class ProjectSerializer(serializers.ModelSerializer):
    """Project serializer"""
    class Meta:
        model = Project
        fields = ('id', 'title', 'description', "workspace", "owner", 'created_at')
        read_only_fields = ('id', "owner", "workspace", 'created_at')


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
