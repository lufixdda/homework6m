from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import ConfirmationCode, CustomUser


class OAuthCodeSerializer(serializers.Serializer):
    code = serializers.CharField()


class AuthValidateSerializer(serializers.Serializer):
    email = serializers.EmailField(help_text="User's email address")
    password = serializers.CharField(
        write_only=True,
        style={"input_type": "password"},
        help_text="User's password"
    )

    def validate(self, attrs):
        email = attrs.get("email")
        password = attrs.get("password")
        if not email or not password:
            raise ValidationError("Both email and password are required.")
        return attrs


class RegisterValidateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        style={"input_type": "password"},
        help_text="User's password"
    )
    password_confirm = serializers.CharField(
        write_only=True,
        style={"input_type": "password"},
        help_text="Confirm password"
    )
    phone_number = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=20,
        help_text="Phone number (required for superusers only)"
    )

    class Meta:
        model = CustomUser
        fields = ["email", "password", "password_confirm", "phone_number", "birthdate"]
        extra_kwargs = {
            "email": {"help_text": "User's email address (used for login)"},
        }

    def validate_email(self, email):
        if CustomUser.objects.filter(email=email).exists():
            raise ValidationError("User with this email already exists!")
        return email

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise ValidationError({"password_confirm": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        return CustomUser.objects.create_user(**validated_data, is_active=False)


class ConfirmationSerializer(serializers.Serializer):
    user_id = serializers.IntegerField(help_text="ID of the user to confirm")
    code = serializers.CharField(max_length=6, help_text="6-digit confirmation code")

    def validate(self, attrs):
        user_id = attrs.get("user_id")
        code = attrs.get("code")

        try:
            user = CustomUser.objects.get(id=user_id)
        except CustomUser.DoesNotExist:
            raise ValidationError("User does not exist!")

        try:
            confirmation_code = ConfirmationCode.objects.get(user=user)
        except ConfirmationCode.DoesNotExist:
            raise ValidationError("Confirmation code not found!")

        if confirmation_code.code != code:
            raise ValidationError("Invalid confirmation code!")

        return attrs


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["birthdate"] = user.birthdate.isoformat() if user.birthdate else None
        return token
