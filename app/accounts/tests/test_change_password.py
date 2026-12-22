from common.factories import accounts_factories as f
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class TestChangePasswordView(APITestCase):
    """Test cases for ChangePassword view."""

    @classmethod
    def setUpTestData(cls):
        cls.url = reverse("accounts:change_password")

        cls.user = f.create_test_user()

        cls.data = {
            "old_password": "test-password",
            "new_password": "new-password",
            "confirm_password": "new-password",
        }

    def test_change_password_success(self):
        """Change password successfully."""

        self.client.force_authenticate(user=self.user)
        response = self.client.post(
            self.url,
            data=self.data,
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)

        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(self.data["new_password"]))

    def test_change_password_fails(self):
        """Change password fails with invalid data."""

        self.data["old_password"] = "test-password2"

        self.client.force_authenticate(user=self.user)
        response = self.client.post(
            self.url,
            data=self.data,
        )

        self.assertEqual(
            response.status_code, status.HTTP_400_BAD_REQUEST, response.data
        )
        self.assertFalse(self.user.check_password(self.data["new_password"]))
