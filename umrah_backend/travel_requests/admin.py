from django.contrib import admin

from .models import TravelRequest, TravelRequestCustomer


class TravelRequestCustomerInline(admin.TabularInline):
    model = TravelRequestCustomer
    extra = 0
    can_delete = False
    readonly_fields = ("travel_request", "customer", "snapshot", "created_at", "updated_at")


@admin.register(TravelRequest)
class TravelRequestAdmin(admin.ModelAdmin):
    list_display = ("request_number", "company", "agent", "contract", "status", "departure_date", "created_at")
    list_filter = ("status", "company")
    search_fields = ("request_number", "company__name", "agent__name", "contract__contract_number")
    readonly_fields = ("request_number", "company", "agent", "contract", "status", "submitted_at", "created_at", "updated_at")
    inlines = (TravelRequestCustomerInline,)

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(TravelRequestCustomer)
class TravelRequestCustomerAdmin(admin.ModelAdmin):
    list_display = ("travel_request", "customer", "created_at")
    search_fields = ("travel_request__request_number", "customer__full_name")
    readonly_fields = ("travel_request", "customer", "snapshot", "created_at", "updated_at")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
