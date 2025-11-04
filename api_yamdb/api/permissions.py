from rest_framework.permissions import SAFE_METHODS, BasePermission


class BaseRolePermission(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_admin


class Permissions(BasePermission):
    def has_permission(self, request, view):
        return (
            request.method in SAFE_METHODS or request.user.is_authenticated
        )

    def has_object_permission(self, request, view, obj):
        return (request.method in SAFE_METHODS
                or request.user.is_admin
                or request.user.is_moderator
                or obj.author == request.user)


class AdminOrReadOnly(BaseRolePermission):
    def has_permission(self, request, view):
        return (request.method in SAFE_METHODS
                or super().has_permission(request, view))


class IsAdminPermission(BaseRolePermission):
    def has_permission(self, request, view):
        return super().has_permission(request, view)
