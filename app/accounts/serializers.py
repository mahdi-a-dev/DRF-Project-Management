from django.contrib.auth import get_user_model
from django.contrib.auth import password_validation
from django.core.exceptions import ValidationError as DjangoValidationError

from rest_framework import serializers

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    """
    User Registration Serializer.
    """
    class Meta:
        model = User
        fields = ["id", "username", "password", "email" ,"first_name", "last_name"]
        extra_kwargs = {
            "email": {"required": False},
            "first_name": {"required": False},
            "last_name": {"required": False},
            "password": {"write_only": True, "trim_whitespace": True},
        }
        read_only_fields = ["id"]
        
    def validate(self, attrs):
        """
        Validate the password is correct.
        """
        user = User(username=attrs.get("username"))

        # Validate the password
        try:
            password_validation.validate_password(
                attrs.get("password"),
                user=user
            )
        
        except DjangoValidationError as exc:
            raise serializers.ValidationError(
                {"password": exc.messages}
            )
        
        return attrs
    
    def create(self, validated_data):
        """
        Create and return a new user instance.
        """
        return User.objects.create_user(**validated_data)


class UserDetailSerializer(serializers.ModelSerializer):
    """
    User Detail Serializer.
    """
    class Meta:
        model = User
        fields = ["id", "username", "first_name", "last_name", "email"]
        read_only_fields = ["id"]


class ChangePasswordSerializer(serializers.Serializer):
    """
    User Change Password Serializer.
    """
    old_password = serializers.CharField(write_only=True, trim_whitespace=True)
    new_password = serializers.CharField(write_only=True, trim_whitespace=True)
    confirm_password = serializers.CharField(write_only=True, trim_whitespace=True)

    def validate(self, attrs):
        """
        Validate the old password and new_password are correct.
        """
        user = self.context["request"].user

        old_password = attrs.get("old_password")
        new_password = attrs.get("new_password")
        confirm_password = attrs.get("confirm_password")

        # Check the current password
        if not user.check_password(old_password):
            raise serializers.ValidationError(
                {"old_password": "Current password is incorrect."}
            )

        # Check the new password confirmation
        if new_password != confirm_password:
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})

        # Validate new password
        try:
            password_validation.validate_password(new_password, user=user)

        except DjangoValidationError as exc:
            raise serializers.ValidationError({"new_password": exc.messages})

        return attrs

    def save(self, **kwargs):
        """
        Save the user with new password.
        """
        user = self.context["request"].user

        user.set_password(self.validated_data["new_password"])
        user.save()

        return user
