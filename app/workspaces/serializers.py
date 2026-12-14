from rest_framework import serializers
from django.contrib.auth import get_user_model
from workspaces.models import Workspace, WorkspaceMember

User = get_user_model()


class UserSummarySerializer(serializers.ModelSerializer):
    """Displaying user's summary information."""
    class Meta:
        model = User
        fields = ["id", "username"]
        read_only_fields = ["id", "username"]


class WorkspaceSerializer(serializers.ModelSerializer):
    """Workspace serializer to read/create/update/delete."""
    owner = UserSummarySerializer(read_only=True)

    class Meta:
        model = Workspace
        fields = ["id", "owner", "title", "description", "created_at"]
        read_only_fields = ["id", "owner", "created_at"]


class WorkspaceMemberSerializer(serializers.ModelSerializer):
    """WorkspaceMember serializer to read/create/update/delete."""
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    workspace = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = WorkspaceMember
        fields = ["id", "workspace", "user", "role", "joined_at"]
        read_only_fields = ["id", "joined_at"]

    def validate_user(self, user):
        """Check if user is a owner or duplicate member."""
        workspace_id = self.context["view"].kwargs["workspace_id"]

        workspace = Workspace.objects.filter(
            pk=workspace_id
        ).only("owner_id").first()

        if workspace is None:
            raise serializers.ValidationError("Workspace does not exist.")

        if workspace.owner_id == user.id:
            raise serializers.ValidationError("Workspace owner cannot be a member.")

        if self.instance and self.instance.user == user:
            return user

        if WorkspaceMember.objects.filter(workspace=workspace, user=user).exists():
            raise serializers.ValidationError("This user is already a member of this workspace.")

        return user
