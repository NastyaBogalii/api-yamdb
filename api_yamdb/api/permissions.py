from rest_framework.permissions import BasePermission, SAFE_METHODS


class UsersPermission(BasePermission):
    """Работать с пользователями может только администратор."""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.is_admin
        )


class CommentReviewsPermissions(BasePermission):
    """Комментарии и отзывы могут читать все,
    а редактировать и удалять - только админ, модератор, автор."""
    def has_permission(self, request, view):
        return (
            request.method in SAFE_METHODS or request.user.is_authenticated
        )

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        if (request.user.is_authenticated and (
           request.user.is_admin or request.user.is_moderator)):
            return True
        return (
            request.method in ('PUT', 'PATCH', 'DELETE')
            and obj.author == request.user
        )


class AdminOrReadOnly(BasePermission):
    """Изменять может только админ, остальные только могут читать."""
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return (
            request.user.is_authenticated and request.user.admin
        )
