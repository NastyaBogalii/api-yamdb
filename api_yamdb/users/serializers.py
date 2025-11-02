from rest_framework import serializers
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import AccessToken

from .utils import send_confirmation_code
from .models import ConfirmationCode

User = get_user_model()


class SignupSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()

    def validate(self, data):
        if data['username'].lower() == 'me':
            raise serializers.ValidationError('Имя "me" запрещено.')
        return data

    def create(self, validated_data):
        user, _ = User.objects.get_or_create(**validated_data)
        send_confirmation_code(user)
        return user


class TokenSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    confirmation_code = serializers.CharField(max_length=6)

    def validate(self, data):
        user = User.objects.filter(username=data['username']).first()
        if not user:
            raise serializers.ValidationError('Пользователь не найден.')

        code_record = getattr(user, 'confirmation', None)
        if not code_record or code_record.code != data['confirmation_code']:
            raise serializers.ValidationError('Неверный код подтверждения.')

        if not code_record.is_valid():
            raise serializers.ValidationError('Код подтверждения истёк.')

        return {'token': str(AccessToken.for_user(user))}
