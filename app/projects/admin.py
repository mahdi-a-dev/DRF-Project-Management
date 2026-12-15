from django.contrib import admin

from projects.models import Project, ProjectMember


@admin.register(Project)
class WorkspaceAdmin(admin.ModelAdmin):
    list_display = ["title", "owner", "created_at", "updated_at"]
    search_fields = ["title"]
    list_filter = ["owner", "created_at", "updated_at"]


@admin.register(ProjectMember)
class WorkspaceMemberAdmin(admin.ModelAdmin):
    list_display = ["project", "user", "joined_at"]
    search_fields = ["project", "user", "joined_at"]
    list_filter = ["project", "user", "joined_at"]
    readonly_fields = ["joined_at"]
