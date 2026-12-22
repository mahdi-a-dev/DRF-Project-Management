from common.factories import accounts_factories as f
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class ObtainToken(APITestCase):
    """Test cases for obtain token."""

    @classmethod
    def setUpTestData(cls):
        cls.url = reverse("accounts:token")

        cls.data = {
            "username": "testUser",
            "password": "StrongPassword123!",
        }

        cls.user = f.create_test_user(
            username=cls.data["username"],
            password=cls.data["password"],
        )

    def test_obtain_token_success(self):
        """Obtain token successfully."""

        response = self.client.post(
            self.url,
            self.data,
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)

        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_unauthorized_user(self):
        """Obtain token for unauthorized user."""

        response = self.client.post(
            self.url,
            data={
                "username": "testUser",
                "password": "Invalid-Password",
            },
        )

        self.assertEqual(
            response.status_code, status.HTTP_401_UNAUTHORIZED, response.data
        )

        self.assertNotIn("access", response.data)
        self.assertNotIn("refresh", response.data)
