from django.contrib import admin

from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("full_name", "company", "agent", "nationality", "is_active", "created_at")
    list_filter = ("company", "is_active", "gender", "nationality")
    search_fields = ("full_name", "company__name", "agent__name")
    readonly_fields = ("id", "company", "created_by", "agent", "created_at", "updated_at")
    ordering = ("full_name", "created_at")

    def has_module_permission(self, request):
        return bool(request.user.is_active and request.user.is_superuser)

    def has_view_permission(self, request, obj=None):
        return self.has_module_permission(request)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return self.has_module_permission(request)

    def has_delete_permission(self, request, obj=None):
        return False
