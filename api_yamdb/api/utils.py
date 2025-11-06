from django.conf import settings
from django.core.mail import send_mail
from rest_framework import serializers

from reviews.constants import USER_SELF_ENDPOINT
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
    if username == USER_SELF_ENDPOINT:
        raise serializers.ValidationError(
            f'username не может быть {USER_SELF_ENDPOINT}')
    return username
