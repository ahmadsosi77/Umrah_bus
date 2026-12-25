from django.conf import settings
from rest_framework import serializers
from rest_framework.exceptions import APIException

from .models import Passport, PassportDocument


class PassportUploadTooLarge(APIException):
    status_code = 413
    default_detail = "حجم الصورة يتجاوز الحد المسموح."
    default_code = "upload_too_large"


class PassportUploadField(serializers.FileField):
    def to_internal_value(self, data):
        size = getattr(data, "size", 0)
        if size > settings.MAX_PASSPORT_UPLOAD_BYTES:
            raise PassportUploadTooLarge()
        return super().to_internal_value(data)


class PassportImageOnlySerializer(serializers.Serializer):
    image = PassportUploadField()


class PassportSerializer(serializers.ModelSerializer):
    current_document_id = serializers.UUIDField(read_only=True)

    class Meta:
        model = Passport
        fields = ("id", "company", "customer", "passport_number", "issuing_country", "nationality", "issue_date", "expiry_date", "current_document_id", "created_by", "created_at", "updated_at")
        read_only_fields = fields


class PassportWriteSerializer(serializers.Serializer):
    company_id = serializers.UUIDField(required=False, write_only=True)
    customer_id = serializers.UUIDField(required=False, write_only=True)
    passport_number = serializers.CharField(max_length=40, required=False, allow_blank=True)
    issuing_country = serializers.CharField(max_length=100, required=False, allow_blank=True)
    nationality = serializers.CharField(max_length=100, required=False, allow_blank=True)
    issue_date = serializers.DateField(required=False, allow_null=True)
    expiry_date = serializers.DateField(required=False, allow_null=True)

    def to_internal_value(self, data):
        allowed = {"company_id", "customer_id", "passport_number", "issuing_country", "nationality", "issue_date", "expiry_date"}
        extra = set(data.keys()) - allowed
        if extra: raise serializers.ValidationError({key: "هذا الحقل غير مسموح." for key in sorted(extra)})
        return super().to_internal_value(data)

    def validate(self, attrs):
        start = attrs.get("issue_date", getattr(self.instance, "issue_date", None))
        end = attrs.get("expiry_date", getattr(self.instance, "expiry_date", None))
        if start and end and end < start: raise serializers.ValidationError({"expiry_date": "يجب ألا يسبق تاريخ الانتهاء تاريخ الإصدار."})
        return attrs


class PassportDocumentSerializer(serializers.ModelSerializer):
    download_url = serializers.SerializerMethodField()

    class Meta:
        model = PassportDocument
        fields = ("id", "passport", "original_filename", "content_type", "file_size", "download_url", "created_at")
        read_only_fields = fields

    def get_download_url(self, obj) -> str:
        return f"/api/passports/documents/{obj.pk}/download/"


class UploadPassportImageSerializer(serializers.Serializer):
    image = PassportUploadField()
    traveler_id = serializers.UUIDField(required=False, write_only=True)
    passport_id = serializers.UUIDField(required=False, write_only=True)
    passport_number = serializers.CharField(max_length=40, required=False, allow_blank=True)
    issuing_country = serializers.CharField(max_length=100, required=False, allow_blank=True)
    nationality = serializers.CharField(max_length=100, required=False, allow_blank=True)
    issue_date = serializers.DateField(required=False, allow_null=True)
    expiry_date = serializers.DateField(required=False, allow_null=True)

    def validate_image(self, value):
        if value.size <= 0:
            raise serializers.ValidationError("الملف فارغ أو غير صالح.")
        return value

    def to_internal_value(self, data):
        allowed = {"image", "traveler_id", "passport_id", "passport_number", "issuing_country", "nationality", "issue_date", "expiry_date"}
        extra = set(data.keys()) - allowed
        if extra: raise serializers.ValidationError({key: "هذا الحقل غير مسموح." for key in sorted(extra)})
        return super().to_internal_value(data)


class AssignPassportSerializer(serializers.Serializer):
    traveler_id = serializers.UUIDField()
    passport_id = serializers.UUIDField()
    document_id = serializers.UUIDField()

    def to_internal_value(self, data):
        allowed = {"traveler_id", "passport_id", "document_id"}
        extra = set(data.keys()) - allowed
        if extra: raise serializers.ValidationError({key: "هذا الحقل غير مسموح." for key in sorted(extra)})
        return super().to_internal_value(data)
