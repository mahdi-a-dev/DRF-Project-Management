from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.serializers import (
    ChangePasswordSerializer,
    RegisterSerializer,
    UserDetailSerializer,
)


class RegisterAPIView(APIView):
    """
    User Registration API View.
    """

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        RegisterSerializer()

        if serializer.is_valid():
            user = serializer.save()

            return Response(
                {
                    "detail": "Registration successful.",
                    "user": {"id": user.id, "username": user.username},
                },
                status=status.HTTP_201_CREATED,
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserDetailAPIView(APIView):
    """
    User Detail API View.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Get User Detail.
        """
        serializer = UserDetailSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request):
        """
        Update User Detail.
        """
        serializer = UserDetailSerializer(request.user, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ChangePasswordAPIView(APIView):
    """
    User Change Password API View.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(
            context={"request": request}, data=request.data
        )

        if serializer.is_valid():
            serializer.save()
            return Response(
                {"detail": "password changed successfully."}, status=status.HTTP_200_OK
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
