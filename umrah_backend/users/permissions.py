from rest_framework.permissions import BasePermission


class IsRole(BasePermission):
    """Allow access only to an active user with the role named by the view."""

    required_role = None

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and user.is_active
            and self.required_role
            and user.role == self.required_role
        )


class IsAdminUser(IsRole):
    required_role = "admin"


class IsAgent(IsRole):
    required_role = "agent"


class IsRegularUser(IsRole):
    required_role = "user"


class IsPlatformAdmin(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.is_active and user.is_superuser)
