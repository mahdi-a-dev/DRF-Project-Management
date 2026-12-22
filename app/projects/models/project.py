from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import models
from workspaces.models import WorkspaceMember

User = get_user_model()


class Project(models.Model):
    """Represents a project"""

    workspace = models.ForeignKey(
        "workspaces.Workspace", on_delete=models.CASCADE, related_name="projects"
    )
    owner = models.ForeignKey(
        User, on_delete=models.PROTECT, related_name="owned_projects"
    )

    title = models.CharField(max_length=200)
    description = models.TextField(max_length=1000, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        """
        Checks that owner is admin member or owner of the workspace.
        """
        if self.owner_id == self.workspace.owner_id:
            return

        admin_member = WorkspaceMember.objects.filter(
            workspace=self.workspace,
            user_id=self.owner_id,
            role=WorkspaceMember.Role.ADMIN,
        ).exists()

        if not admin_member:
            raise ValidationError(
                "Owner must be Admin member or owner of the workspace"
            )

    def save(self, *args, **kwargs):
        # call full_clean before save.
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["-created_at"]
