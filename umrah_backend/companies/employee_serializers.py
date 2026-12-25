from rest_framework import serializers

from .models import CompanyStaff


class EmployeeSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source="user.name", read_only=True)
    full_name = serializers.CharField(source="user.full_name", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    phone = serializers.CharField(source="user.phone", read_only=True)
    is_active = serializers.BooleanField(source="user.is_active", read_only=True)

    class Meta:
        model = CompanyStaff
        fields = ("id", "name", "full_name", "email", "phone", "is_active", "created_at")
        read_only_fields = fields


class EmployeeCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=150, trim_whitespace=True, label="اسم المستخدم")
    full_name = serializers.CharField(max_length=180, trim_whitespace=True, label="الاسم الكامل")
    email = serializers.EmailField(max_length=254, label="البريد الإلكتروني")
    phone = serializers.CharField(max_length=20, trim_whitespace=True, label="رقم الهاتف")

    def to_internal_value(self, data):
        allowed = {"name", "full_name", "email", "phone"}
        forbidden = set(data.keys()) - allowed
        if forbidden:
            raise serializers.ValidationError({key: "هذا الحقل غير مسموح." for key in sorted(forbidden)})
        return super().to_internal_value(data)


class EmployeeUpdateSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=180, trim_whitespace=True, required=False, label="الاسم الكامل")
    phone = serializers.CharField(max_length=20, trim_whitespace=True, required=False, label="رقم الهاتف")

    def to_internal_value(self, data):
        allowed = {"full_name", "phone"}
        forbidden = set(data.keys()) - allowed
        if forbidden:
            raise serializers.ValidationError({key: "هذا الحقل غير مسموح." for key in sorted(forbidden)})
        return super().to_internal_value(data)
