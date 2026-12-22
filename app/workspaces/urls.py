from django.urls import path

from workspaces import views

app_name = "workspaces"

urlpatterns = [
    # workspace
    path("", views.WorkspaceListCreateAPIView.as_view(), name="list-create"),
    path("<int:pk>/", views.WorkspaceDetailAPIView.as_view(), name="detail"),
    # workspace member
    path(
        "<int:workspace_id>/members/",
        views.WorkspaceMemberListCreateAPIView.as_view(),
        name="member-list-create",
    ),
    path(
        "<int:workspace_id>/members/<int:member_id>/",
        views.WorkspaceMemberDetailAPIView.as_view(),
        name="member-detail",
    ),
]
