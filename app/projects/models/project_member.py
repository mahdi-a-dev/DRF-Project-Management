from django.core.exceptions import ValidationError
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class ProjectMember(models.Model):
    """Represents a project member"""
    project = models.ForeignKey("Project", on_delete=models.CASCADE, related_name="members")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="project_memberships")

    joined_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user_id} - {self.project.title}"

    def clean(self):
        """Checks that the owner of workspace and project be project member"""

        if self.user_id == self.project.workspace.owner_id:
            raise ValidationError("User cannot be a workspace owner")

        if self.user_id == self.project.owner_id:
            raise ValidationError("User cannot be the project owner")

    def save(self, *args, **kwargs):
        # call full_clean before save.
        self.full_clean()
        super().save(*args, **kwargs)

    class Meta:
        ordering = ['-joined_at']
        constraints = [
            models.UniqueConstraint(
                fields=['project', 'user'],
                name='unique_project_member',
            )
        ]