from django.core.exceptions import ValidationError
from django.utils import timezone
from rest_framework import serializers


def validate_year(year):
    current_year = timezone.now().year
    if year < 1:
        raise ValidationError('Год не может быть меньше 1')
    if year > current_year:
        raise ValidationError(
            f'Год выпуска не может быть больше текущего ({current_year})'
        )
    return year


def validate_score(self, value):
    if not 1 <= value <= 10:
        raise serializers.ValidationError(
            'Оценка должна быть в диапазоне от 1 до 10')
    return value
