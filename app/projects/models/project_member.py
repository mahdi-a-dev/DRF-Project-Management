from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import models
from workspaces.models import WorkspaceMember

User = get_user_model()


class ProjectMember(models.Model):
    """Represents a project member"""

    project = models.ForeignKey(
        "Project", on_delete=models.CASCADE, related_name="members"
    )
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="project_memberships"
    )

    joined_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user_id} - {self.project.title}"

    def clean(self):
        """
        Checks that user is member of the project's workspace
        and prevent workspace owners and project owners from
        being added as project members.
        """
        is_workspace_member = WorkspaceMember.objects.filter(
            workspace_id=self.project.workspace_id, user_id=self.user_id
        ).exists()

        if self.user_id == self.project.owner_id:
            raise ValidationError("User cannot be the project owner")

        if self.user_id == self.project.workspace.owner_id:
            raise ValidationError("User cannot be a workspace owner")

        if not is_workspace_member:
            raise ValidationError("User must be a member of the project's workspace")

    def save(self, *args, **kwargs):
        # call full_clean before save.
        self.full_clean()
        super().save(*args, **kwargs)

    class Meta:
        ordering = ["-joined_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["project", "user"],
                name="unique_project_member",
            )
        ]
