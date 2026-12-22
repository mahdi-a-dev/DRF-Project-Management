from common.factories import accounts_factories as f
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class TestTokenBlacklistView(APITestCase):
    """Test cases for token blacklist view."""

    @classmethod
    def setUpTestData(cls):
        cls.url = reverse("accounts:token_blacklist")

        cls.data = {
            "username": "testUser",
            "password": "StrongPassword123!",
        }

        cls.user = f.create_test_user(
            username=cls.data["username"],
            password=cls.data["password"],
        )

    def test_blacklist_token_success(self):
        """Blacklist a valid refresh token."""

        obtain_response = self.client.post(reverse("accounts:token"), data=self.data)
        self.assertEqual(obtain_response.status_code, status.HTTP_200_OK)
        refresh = obtain_response.data["refresh"]

        response = self.client.post(self.url, data={"refresh": refresh})

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)

    def test_blacklist_invalid_token(self):
        """Blacklisting an invalid token fails."""

        response = self.client.post(self.url, data={"refresh": "invalid-refresh-token"})

        self.assertEqual(
            response.status_code, status.HTTP_401_UNAUTHORIZED, response.data
        )

    def test_blacklist_missing_token(self):
        """Blacklisting without a refresh token fails."""

        response = self.client.post(self.url, data={})

        self.assertEqual(
            response.status_code, status.HTTP_400_BAD_REQUEST, response.data
        )
