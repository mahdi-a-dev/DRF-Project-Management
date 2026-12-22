from django.urls import path
from rest_framework_simplejwt.views import (
    token_blacklist,
    token_obtain_pair,
    token_refresh,
)

from accounts import views

app_name = "accounts"

urlpatterns = [
    path("register/", views.RegisterAPIView.as_view(), name="register"),
    path("token/", token_obtain_pair, name="token"),
    path("token/refresh/", token_refresh, name="token_refresh"),
    path("token/blacklist/", token_blacklist, name="token_blacklist"),
    path("me/", views.UserDetailAPIView.as_view(), name="me"),
    path(
        "change_password/",
        views.ChangePasswordAPIView.as_view(),
        name="change_password",
    ),
]
