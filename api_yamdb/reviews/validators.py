from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.utils import timezone


def validate_year(year):
    current_year = timezone.now().year
    if year > current_year:
        raise ValidationError(
            f'Год выпуска {year} не может быть больше текущего {current_year}'
        )
    return year


def username_validator_me(username):
    if username == 'me':
        raise ValidationError('Нельзя использовать имя "me".')


username_validator = RegexValidator(
    regex=r'^[\w.@+-]+\Z',
    message=r'Поле "username" должно содержать только символы: r"^[\w.@+-]+\Z"'
)
