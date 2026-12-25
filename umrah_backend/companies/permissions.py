from rest_framework.permissions import BasePermission


class IsCompanyAdmin(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated or not user.is_active or user.role != "admin":
            return False
        staff = getattr(user, "company_staff", None)
        return bool(staff and staff.is_active and staff.company.is_active)

class IsCompanyStaff(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated or not user.is_active or user.role not in {"admin", "user"}:
            return False
        staff = getattr(user, "company_staff", None)
        return bool(staff and staff.is_active and staff.company.is_active)


