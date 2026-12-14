from django.core.exceptions import ValidationError
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class WorkspaceMember(models.Model):
    """Represents a workspace member"""

    class Role(models.TextChoices):
        ADMIN = "admin"
        MEMBER = "member"

    workspace = models.ForeignKey(
        "Workspace",
        on_delete=models.CASCADE,
        related_name="members"
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="workspace_membership"
    )
    role = models.CharField(
        max_length=6,
        choices=Role.choices,
        default=Role.MEMBER
    )

    joined_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user_id} - {self.workspace.title}"

    def clean(self):
        """Checks that the owner cannot be workspace member"""

        if self.user_id == self.workspace.owner_id:
            raise ValidationError({"user": "User cannot be the owner"})

    def save(self, *args, **kwargs):
        # call full_clean before save.
        self.full_clean()
        super().save(*args, **kwargs)

    class Meta:
        db_table = "workspace_member"
        ordering = ["-joined_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "workspace"],
                name="unique_workspace_member"
            )
        ]
