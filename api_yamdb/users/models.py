from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models

from reviews.validators import username_validator


class User(AbstractUser):
    USER = 'user'
    MODERATOR = 'moderator'
    ADMIN = 'admin'
    USER_LEVELS = (
        (USER, 'Пользователь'),
        (MODERATOR, 'Модератор'),
        (ADMIN, 'Администратор')
    )
    username = models.CharField(
        'Никнейм',
        max_length=settings.USERNAME_MAX_LENGTH,
        unique=True,
        validators=(username_validator,)
    )
    first_name = models.CharField(
        'Имя пользователя',
        max_length=settings.USERNAME_MAX_LENGTH,
        null=True, blank=True)
    last_name = models.CharField(
        'Фамилия пользователя',
        max_length=settings.USERNAME_MAX_LENGTH, null=True, blank=True)
    role = models.CharField(
        'Роль',
        max_length=max(len(level[0]) for level in USER_LEVELS),
        choices=USER_LEVELS,
        default=USER
    )
    bio = models.TextField(
        'О себе',
        blank=True
    )
    email = models.EmailField(
        blank=True,
        unique=True,
        max_length=settings.EMAIL_MAX_LENGTH,
        verbose_name='Эл. почта'
    )
    confirmation_code = models.CharField(
        'Код подтверждения',
        max_length=settings.CONFIRMATION_CODE_MAX_LENGTH,
        null=True,
    )

    @property
    def is_admin(self):
        return self.role == User.ADMIN or self.is_staff

    @property
    def is_moderator(self):
        return self.role == User.MODERATOR

    @property
    def is_user(self):
        return self.role == User.USER

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ('last_name',)
        constraints = [
            models.UniqueConstraint(
                fields=['username', 'email'],
                name='unique_username_email')
        ]

    def __str__(self):
        return self.username
