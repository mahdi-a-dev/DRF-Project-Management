from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from common.factories import accounts_factories as f

User = get_user_model()


class TestTokenRefreshView(APITestCase):
    """Test cases for token refresh view."""
    @classmethod
    def setUpTestData(cls):
        cls.url = reverse("accounts:token_refresh")

        cls.data = {
            "username": "testUser",
            "password": "StrongPassword123!",
        }

        cls.user = f.create_test_user(
            username=cls.data["username"],
            password=cls.data["password"],
        )

    def test_refresh_token_success(self):
        """Refresh access token using a valid refresh token."""

        obtain_response = self.client.post(
            reverse("accounts:token"), data=self.data
        )
        self.assertEqual(obtain_response.status_code, status.HTTP_200_OK)
        refresh = obtain_response.data["refresh"]

        response = self.client.post(self.url, data={"refresh": refresh})

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertIn("access", response.data)

    def test_refresh_token_invalid(self):
        """Refresh with an invalid refresh token fails."""

        response = self.client.post(
            self.url, data={"refresh": "invalid-refresh-token"}
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED, response.data)

    def test_refresh_token_missing(self):
        """Refresh without a refresh token fails."""

        response = self.client.post(self.url, data={})

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST, response.data)
