from django.contrib import admin

from .models import Contract


@admin.register(Contract)
class ContractAdmin(admin.ModelAdmin):
    list_display = ("contract_number", "title", "company", "start_date", "end_date", "is_active")
    list_filter = ("company", "is_active", "start_date", "end_date")
    search_fields = ("contract_number", "title", "company__name")
    readonly_fields = ("id", "created_by", "created_at", "updated_at")
    ordering = ("-start_date", "contract_number")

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
