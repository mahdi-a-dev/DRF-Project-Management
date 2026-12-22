from django.contrib.auth import get_user_model
from projects.models import Project
from rest_framework import serializers
from workspaces.models import Workspace

User = get_user_model()


class UserSummarySerializer(serializers.ModelSerializer):
    """User summary serializer"""

    class Meta:
        model = User
        fields = ("id", "username")
        read_only_fields = ("id", "username")


class WorkspaceSummarySerializer(serializers.ModelSerializer):
    """Workspace summary serializer"""

    class Meta:
        model = Workspace
        fields = ("id", "title")
        read_only_fields = ("id", "title")


class ProjectSummarySerializer(serializers.ModelSerializer):
    """Project summary serializer"""

    class Meta:
        model = Project
        fields = ("id", "title")
        read_only_fields = ("id", "title")
