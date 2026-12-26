from django.utils import timezone
from rest_framework import serializers

from .models import Customer


class CustomerSerializer(serializers.ModelSerializer):
    agent_name = serializers.CharField(source="agent.full_name", read_only=True, default=None)
    class Meta:
        model = Customer
        fields = (
            "id", "company", "created_by", "agent", "agent_name", "full_name", "nationality", "date_of_birth", "gender",
            "phone", "email", "notes", "is_active", "created_at", "updated_at",
        )
        read_only_fields = fields


class CustomerWriteSerializer(serializers.Serializer):
    company_id = serializers.UUIDField(required=False, write_only=True, label="الشركة")
    full_name = serializers.CharField(max_length=180, trim_whitespace=True, required=False, label="الاسم الكامل")
    nationality = serializers.CharField(max_length=100, trim_whitespace=True, required=False, allow_blank=True, label="الجنسية")
    date_of_birth = serializers.DateField(required=False, allow_null=True, label="تاريخ الميلاد")
    gender = serializers.ChoiceField(choices=Customer.Gender.choices, required=False, allow_blank=True, label="الجنس")
    phone = serializers.CharField(max_length=30, trim_whitespace=True, required=False, allow_blank=True, label="رقم الهاتف")
    email = serializers.EmailField(max_length=254, required=False, allow_blank=True, label="البريد الإلكتروني")
    notes = serializers.CharField(required=False, allow_blank=True, label="ملاحظات")

    def to_internal_value(self, data):
        allowed = {"company_id", "full_name", "nationality", "date_of_birth", "gender", "phone", "email", "notes"}
        forbidden = set(data.keys()) - allowed
        if forbidden:
            raise serializers.ValidationError({key: "هذا الحقل غير مسموح." for key in sorted(forbidden)})
        return super().to_internal_value(data)

    def validate_date_of_birth(self, value):
        if value and value > timezone.localdate():
            raise serializers.ValidationError("لا يمكن أن يكون تاريخ الميلاد في المستقبل.")
        return value

    def validate_email(self, value):
        return value.strip().casefold()

    def validate(self, attrs):
        if self.instance is None and not attrs.get("full_name"):
            raise serializers.ValidationError({"full_name": "الاسم الكامل مطلوب."})
        return attrs


class EmptyActionSerializer(serializers.Serializer):
    pass
