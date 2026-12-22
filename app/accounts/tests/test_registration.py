from common.factories import accounts_factories as f
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class TestRegistrationView(APITestCase):
    """Test cases for registration view."""

    @classmethod
    def setUpTestData(cls):
        cls.url = reverse("accounts:register")

        cls.data = {
            "username": "testUser",
            "password": "StrongPassword123!",
            "first_name": "test",
            "last_name": "User",
        }

    def test_registration_success(self):
        """A user should be created successfully."""

        response = self.client.post(
            self.url,
            self.data,
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)

        user = User.objects.get(username=self.data["username"])

        self.assertTrue(user.check_password(self.data["password"]))
        self.assertNotIn("password", response.data)

    def test_duplicated_username(self):
        """Registration with duplicated username should fail."""
        f.create_test_user(
            username=self.data["username"], password="AnotherPassword123!"
        )

        response = self.client.post(
            self.url,
            self.data,
        )

        self.assertEqual(
            response.status_code, status.HTTP_400_BAD_REQUEST, response.data
        )

        self.assertEqual(User.objects.filter(username=self.data["username"]).count(), 1)
