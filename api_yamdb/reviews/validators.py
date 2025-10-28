from django.core.exceptions import ValidationError
from django.utils import timezone


def validate_year(year):
    current_year = timezone.now().year
    if year < 1:
        raise ValidationError('Год не может быть меньше 1')
    if year > current_year:
        raise ValidationError(
            f'Год выпуска не может быть больше текущего ({current_year})'
        )
    return year
