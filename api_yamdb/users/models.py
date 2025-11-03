from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    USER = 'user'
    MODERATOR = 'moderator'
    ADMIN = 'admin'
    USER_LEVELS = (
        (USER, "User"),
        (MODERATOR, "Moderator"),
        (ADMIN, "Admin")
    )
    username = models.CharField(
        'Никнейм пользователя',
        max_length=150,
        unique=True,
    )
    first_name = models.CharField(
        'Имя пользователя',
        max_length=150,
        null=True, blank=True)
    last_name = models.CharField(
        'Фамилия пользователя',
        max_length=150, null=True, blank=True)
    role = models.CharField(
        'Роль',
        max_length=32,
        choices=USER_LEVELS,
        default=USER
    )
    bio = models.TextField(
        'О Себе',
        max_length=256,
        blank=True
    )
    email = models.EmailField(blank=True, max_length=254)
    confirmation_code = models.CharField(
        'Код подтверждения',
        max_length=100,
        null=True
    )

    @property
    def is_admin(self):
        return self.role == User.ADMIN or self.is_superuser or self.is_staff

    @property
    def is_moderator(self):
        return self.role == User.MODERATOR

    @property
    def is_user(self):
        return self.role == User.USER

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ('id',)
        constraints = [
            models.UniqueConstraint(
                fields=['username', 'email'],
                name='unique_username_email')
        ]

    def __str__(self):
        return self.username
