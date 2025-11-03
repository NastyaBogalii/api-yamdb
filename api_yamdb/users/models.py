from datetime import timedelta

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class AdvancedUser(AbstractUser):
    USER = 'user'
    MODERATOR = 'moderator'
    ADMIN = 'admin'
    USER_LEVELS = (
        (USER, 'User'),
        (MODERATOR, 'Moderator'),
        (ADMIN, 'Admin')
    )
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
    email = models.EmailField(blank=False, unique=True, max_length=254)

    @property
    def is_admin(self):
        return self.role == AdvancedUser.ADMIN or self.is_superuser

    @property
    def is_moderator(self):
        return self.role == AdvancedUser.MODERATOR

    @property
    def is_user(self):
        return self.role == AdvancedUser.USER


class ConfirmationCode(models.Model):
    user = models.OneToOneField(
        'AdvancedUser',
        on_delete=models.CASCADE,
        related_name='confirmation'
    )
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_valid(self):
        return timezone.now() - self.created_at < timedelta(minutes=10)
