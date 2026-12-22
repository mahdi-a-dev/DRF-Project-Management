from django.urls import path

from projects import views

app_name = "projects"

urlpatterns = [
    path("", views.ProjectListAPIView.as_view(), name="list"),
    path("<int:project_id>/", views.ProjectDetailAPIView.as_view(), name="detail"),
    path(
        "workspaces/<int:workspace_id>/projects/",
        views.WorkspaceProjectListCreateAPIView.as_view(),
        name="workspace_project_list_create",
    ),
    path(
        "<int:project_id>/members/",
        views.ProjectMemberListCreateAPIView.as_view(),
        name="member_list_create",
    ),
    path(
        "<int:project_id>/members/<int:member_id>/",
        views.ProjectMemberDetailAPIView.as_view(),
        name="member_detail",
    ),
]
