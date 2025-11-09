from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.utils import timezone
from rest_framework import serializers


def validate_year(year):
    current_year = timezone.now().year
    if year > current_year:
        raise ValidationError(
            f'Год выпуска {year} не может быть больше текущего {current_year}'
        )
    return year


def validate_username(username):
    username_validator(username)
    if username == settings.USER_SELF_ENDPOINT:
        raise serializers.ValidationError(
            f"username не может быть {settings.USER_SELF_ENDPOINT}"
        )
    return username


username_validator = RegexValidator(
    regex=r'^[\w.@+-]+\Z',
    message=r'Поле "username" должно содержать только символы: r"^[\w.@+-]+\Z"'
)
