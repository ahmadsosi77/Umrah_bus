from django.contrib import admin

from .models import Passport, PassportDocument


class PassportDocumentInline(admin.TabularInline):
    model = PassportDocument
    extra = 0
    can_delete = False
    fields = ("original_filename", "content_type", "file_size", "uploaded_by", "created_at")
    readonly_fields = fields


@admin.register(Passport)
class PassportAdmin(admin.ModelAdmin):
    list_display = ("id", "company", "customer", "issuing_country", "created_at")
    list_filter = ("company", "issuing_country")
    search_fields = ("customer__full_name", "company__name", "issuing_country")
    readonly_fields = ("company", "customer", "passport_number", "issuing_country", "nationality", "issue_date", "expiry_date", "created_by", "current_document", "created_at", "updated_at")
    inlines = (PassportDocumentInline,)

    def has_add_permission(self, request): return False
    def has_change_permission(self, request, obj=None): return False
    def has_delete_permission(self, request, obj=None): return False


@admin.register(PassportDocument)
class PassportDocumentAdmin(admin.ModelAdmin):
    list_display = ("id", "passport", "content_type", "file_size", "uploaded_by", "created_at")
    search_fields = ("passport__customer__full_name", "passport__company__name")
    readonly_fields = ("passport", "original_filename", "content_type", "file_size", "uploaded_by", "created_at")

    def has_add_permission(self, request): return False
    def has_change_permission(self, request, obj=None): return False
    def has_delete_permission(self, request, obj=None): return False
