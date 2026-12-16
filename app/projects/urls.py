from django.urls import path

from projects import views

app_name = "projects"

urlpatterns = [
    path("", views.ProjectListAPIView.as_view()),
    path("<int:project_id>/", views.ProjectDetailAPIView.as_view()),
    path("workspaces/<int:workspace_id>/projects/", views.WorkspaceProjectListCreateAPIView.as_view()),

    path("<int:project_id>/members/", views.ProjectMemberListCreateAPIView.as_view()),
    path("<int:project_id>/members/<int:member_id>/", views.ProjectMemberDetailAPIView.as_view()),

]