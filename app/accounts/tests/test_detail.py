from common.factories import accounts_factories as f
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class TestUserDetailView(APITestCase):
    """Test cases for UserDetail view."""

    @classmethod
    def setUpTestData(cls):
        cls.url = reverse("accounts:me")

        cls.user = f.create_test_user()

    def test_get_user_detail(self):
        """Getting a user detail."""

        self.client.force_authenticate(user=self.user)
        response = self.client.get(
            self.url,
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(self.user.username, response.data["username"])

    def test_update_detail_success(self):
        """Updating a user detail successfully."""

        email = "mohammad@gmail.com"

        self.client.force_authenticate(user=self.user)
        response = self.client.patch(
            self.url,
            data={"email": email},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(email, response.data["email"])

    def test_update_detail_with_invalid_data(self):
        """Updating a user detail fails with invalid data."""

        email = "mohammad@.com"

        self.client.force_authenticate(user=self.user)
        response = self.client.patch(
            self.url,
            data={"email": email},
        )

        self.assertEqual(
            response.status_code, status.HTTP_400_BAD_REQUEST, response.data
        )
        self.assertIn("email", response.data)

        self.user.refresh_from_db()
        self.assertNotEqual(email, self.user.email)
