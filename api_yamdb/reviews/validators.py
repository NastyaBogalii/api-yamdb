from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from rest_framework import serializers
from django.utils import timezone

from .constants import USER_SELF_ENDPOINT


def validate_year(year):
    current_year = timezone.now().year
    if year > current_year:
        raise ValidationError(
            f'Год выпуска {year} не может быть больше текущего {current_year}'
        )
    return year


username_validator = RegexValidator(
    regex=r'^[\w.@+-]+\Z',
    message=r'Поле "username" должно содержать только символы: r"^[\w.@+-]+\Z"',
)


def validate_allowed_username(username):
    username_validator(username)
    if username == USER_SELF_ENDPOINT:
        raise serializers.ValidationError(
            f'username не может быть {USER_SELF_ENDPOINT}'
        )
    return username
