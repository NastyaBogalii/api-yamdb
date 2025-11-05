import random

from django.conf import settings
from django.core.mail import send_mail
from rest_framework import serializers

from reviews.constants import (CONFIRMATION_CODE_CHARS,
                               CONFIRMATION_CODE_MAX_LENGTH,
                               CURRENT_USER_USERNAME)
from reviews.validators import username_validator


def send_email_with_verification_code(email, confirmation_code):
    send_mail(
        subject='Код подтверждения',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
        message=f'Ваш код подтверждения: {confirmation_code}',
        fail_silently=False,
    )


def validate_allowed_username(username):
    username_validator(username)
    if username == CURRENT_USER_USERNAME:
        raise serializers.ValidationError(
            f'username не может быть {CURRENT_USER_USERNAME}')
    return username


def generate_confirmation_code():
    chars = CONFIRMATION_CODE_CHARS
    length = CONFIRMATION_CODE_MAX_LENGTH
    return ''.join(random.choice(chars) for _ in range(length))
