from django.contrib import admin

from workspaces.models import Workspace, WorkspaceMember


@admin.register(Workspace)
class WorkspaceAdmin(admin.ModelAdmin):
    list_display = ["title", "owner", "created_at", "updated_at"]
    search_fields = ["title"]
    list_filter = ["owner", "created_at", "updated_at"]
    actions = ["create_owner", "update_owner", "delete_owner"]


@admin.register(WorkspaceMember)
class WorkspaceMemberAdmin(admin.ModelAdmin):
    list_display = ["workspace", "user", "role", "joined_at", "updated_at"]
    search_fields = ["workspace", "user", "joined_at", "updated_at"]
    list_filter = ["workspace", "user", "joined_at", "updated_at"]
    readonly_fields = ["joined_at", "updated_at"]
