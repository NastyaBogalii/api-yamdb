from django.core.mail import send_mail
import random


def send_confirmation_code(user):
    code = str(random.randint(100000, 999999))
    from .models import ConfirmationCode
    ConfirmationCode.objects.update_or_create(
        user=user, defaults={'code': code})
    send_mail(
        subject='Код подтверждения регистрации',
        message=f'Ваш код подтверждения: {code}',
        from_email=None,
        recipient_list=[user.email],
    )
    return code
