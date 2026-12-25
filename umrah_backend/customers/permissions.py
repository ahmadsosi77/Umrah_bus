from rest_framework.permissions import BasePermission


class CustomerAccessPermission(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.is_active and user.role in {"admin", "user", "agent"})
