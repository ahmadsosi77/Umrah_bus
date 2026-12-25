from django.contrib import admin
from django.db.models import Q

from .models import AgentMembership, Company, CompanyStaff


class CompanyStaffInline(admin.TabularInline):
    model = CompanyStaff
    extra = 0
    autocomplete_fields = ("user",)


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name", "code", "email")
    readonly_fields = ("id", "created_at", "updated_at")
    ordering = ("name",)
    inlines = (CompanyStaffInline,)

    def has_module_permission(self, request):
        return bool(request.user.is_active and request.user.is_superuser)

    def has_view_permission(self, request, obj=None):
        return self.has_module_permission(request)

    def has_add_permission(self, request):
        return self.has_module_permission(request)

    def has_change_permission(self, request, obj=None):
        return self.has_module_permission(request)

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(CompanyStaff)
class CompanyStaffAdmin(admin.ModelAdmin):
    list_display = ("user", "company", "is_active", "created_at")
    list_filter = ("company", "is_active")
    search_fields = ("user__name", "user__full_name", "company__name")
    readonly_fields = ("id", "created_at", "updated_at")
    autocomplete_fields = ("company", "user")

    def get_form(self, request, obj=None, **kwargs):
        request._company_staff_object = obj
        return super().get_form(request, obj, **kwargs)

    def has_module_permission(self, request):
        return bool(request.user.is_active and request.user.is_superuser)

    def has_view_permission(self, request, obj=None):
        return self.has_module_permission(request)

    def has_add_permission(self, request):
        return self.has_module_permission(request)

    def has_change_permission(self, request, obj=None):
        return self.has_module_permission(request)

    def has_delete_permission(self, request, obj=None):
        return False

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        obj = getattr(request, "_company_staff_object", None)
        if db_field.name == "user":
            users = db_field.remote_field.model.objects.filter(role__in=["admin", "user"])
            if obj:
                users = users.filter(Q(company_staff__isnull=True) | Q(pk=obj.user_id))
            else:
                users = users.filter(company_staff__isnull=True)
            kwargs["queryset"] = users
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


@admin.register(AgentMembership)
class AgentMembershipAdmin(admin.ModelAdmin):
    list_display = ("agent", "company", "status", "requested_at", "reviewed_at")
    list_filter = ("company", "status")
    search_fields = ("agent__name", "agent__full_name", "company__name")
    readonly_fields = tuple(field.name for field in AgentMembership._meta.fields)
    ordering = ("-requested_at",)

    def has_module_permission(self, request):
        return bool(request.user.is_active and request.user.is_superuser)

    def has_view_permission(self, request, obj=None):
        return self.has_module_permission(request)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
