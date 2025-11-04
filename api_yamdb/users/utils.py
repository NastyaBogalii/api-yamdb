from django.conf import settings
from django.core.mail import send_mail


def send_email_with_verification_code(email, confirmation_code):
    """
    Отправляет PIN-код подтверждения. Не работает с БД и не обращается к пользователю напрямую.
    """
    send_mail(
        subject='Код подтверждения',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
        message=f'Ваш код подтверждения: {confirmation_code}',
        fail_silently=False,
    )
