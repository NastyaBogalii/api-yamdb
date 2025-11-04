from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from rest_framework import serializers
from rest_framework.generics import get_object_or_404

from reviews.validators import username_validator

from .models import User


class AdminUserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'bio', 'role')

    def validate_username(self, username):
        username_validator(username)
        if username == settings.UNRESOLVED_USERNAME:
            raise serializers.ValidationError(
                f'username не может быть {settings.UNRESOLVED_USERNAME}'
            )
        return username


class UserSerializer(serializers.ModelSerializer):
    """Сериализатор пользователя"""

    class Meta(AdminUserSerializer.Meta):
        read_only_fields = ('role',)


class ConfirmationCodeSerializer(serializers.Serializer):
    """Сериализатор получения кода подтверждения."""

    username = serializers.RegexField(
        regex=settings.USERNAME_REGEX,
        max_length=settings.USERNAME_MAX_LENGTH,
        required=True
    )
    email = serializers.EmailField(
        max_length=settings.EMAIL_MAX_LENGTH,
        required=True
    )

    def validate_username(self, username):
        username_validator(username)
        if username == settings.UNRESOLVED_USERNAME:
            raise serializers.ValidationError(
                f'username не может быть {settings.UNRESOLVED_USERNAME}'
            )
        return username


class TokenSerializer(serializers.Serializer):
    """Сериализатор получения токена."""
    username = serializers.CharField(
        max_length=settings.USERNAME_MAX_LENGTH,
        required=True
    )
    confirmation_code = serializers.CharField(
        max_length=settings.CONFIRMATION_CODE_MAX_LENGTH,
        required=True
    )

    def validate(self, data):
        user = get_object_or_404(User, username=data['username'])
        if not default_token_generator.check_token(user, data['confirmation_code']):
            raise serializers.ValidationError(
                {'confirmation_code': 'Неверный confirmation_code'}
            )
        return data
