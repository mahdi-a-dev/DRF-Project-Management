from django.contrib import admin

from workspaces.models import Workspace, WorkspaceMember


@admin.register(Workspace)
class WorkspaceAdmin(admin.ModelAdmin):
    list_display = ["title", "owner", "created_at", "updated_at"]
    search_fields = ["title", "owner__username"]
    list_filter = ["created_at", "updated_at"]
    readonly_fields = ["created_at", "updated_at"]


@admin.register(WorkspaceMember)
class WorkspaceMemberAdmin(admin.ModelAdmin):
    list_display = ["workspace", "user", "role", "joined_at", "updated_at"]
    search_fields = ["workspace__title", "user__username"]
    list_filter = ["joined_at", "updated_at"]
    readonly_fields = ["joined_at", "updated_at"]
    list_editable = ["role"]
