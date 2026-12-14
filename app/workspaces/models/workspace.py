from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()

class Workspace(models.Model):
    """Represents a Workspace"""
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="owned_workspaces"
    )

    title = models.CharField(max_length=250)
    description = models.TextField(max_length=1000, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["-created_at"]
