from django.contrib import admin

from tasks.models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "description",
        "created_by",
        "assigned_to",
        "status",
        "created_at",
        "updated_at",
    )
