from django.urls import path

from tasks import views

app_name = "tasks"

urlpatterns = [
    path("", views.TaskListAPIView.as_view(), name="list"),
    path(
        "projects/<int:project_id>/",
        views.ProjectTaskListCreateAPIView.as_view(),
        name="project_task_list_create",
    ),
    path("<int:pk>/", views.TaskDetailAPIView.as_view(), name="task_detail"),
    path("<int:pk>/status/", views.ChangeStatusAPIView.as_view(), name="change_status"),
]
