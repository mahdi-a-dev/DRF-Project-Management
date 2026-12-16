from django.contrib import admin

from projects.models import Project, ProjectMember


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ["title", "owner", "created_at", "updated_at"]
    search_fields = ["title", "owner__username"]
    list_filter = ["created_at", "updated_at"]


@admin.register(ProjectMember)
class ProjectMemberAdmin(admin.ModelAdmin):
    list_display = ["project", "user", "joined_at"]
    search_fields = ["project__title", "user__username"]
    list_filter = ["joined_at"]
    readonly_fields = ["joined_at"]
