from django.contrib.auth import password_validation
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from drf_spectacular.utils import OpenApiTypes, extend_schema_field

from .tokens import email_verification_token, password_recovery_token

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    company_relationship = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id", "name", "full_name", "email", "phone", "role", "is_active", "email_verified", "date_joined",
            "company_relationship",
        )
        read_only_fields = fields

    @extend_schema_field(OpenApiTypes.OBJECT)
    def get_company_relationship(self, user):
        if user.role in {"admin", "user"}:
            staff = getattr(user, "company_staff", None)
            if staff and staff.is_active:
                return {"kind": "staff", "company": {"id": str(staff.company_id), "name": staff.company.name}}
            return None
        if user.role == "agent":
            memberships = user.agent_memberships.select_related("company").order_by("company__name")
            return {
                "kind": "agent",
                "memberships": [
                    {"company_id": str(item.company_id), "company_name": item.company.name, "status": item.status}
                    for item in memberships
                ],
            }
        return None


class RegistrationSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=150, trim_whitespace=True, label="اسم المستخدم")
    full_name = serializers.CharField(max_length=180, trim_whitespace=True, label="الاسم الكامل")
    email = serializers.EmailField(max_length=254, label="البريد الإلكتروني")
    phone = serializers.CharField(max_length=20, trim_whitespace=True, label="رقم الهاتف")
    password = serializers.CharField(write_only=True, trim_whitespace=False, label="كلمة المرور")
    password_confirm = serializers.CharField(write_only=True, trim_whitespace=False, label="تأكيد كلمة المرور")

    def to_internal_value(self, data):
        allowed = {"name", "full_name", "email", "phone", "password", "password_confirm"}
        supplied = set(data.keys())
        forbidden = supplied - allowed
        if forbidden:
            raise ValidationError({key: "هذا الحقل غير مسموح في التسجيل العام." for key in sorted(forbidden)})
        return super().to_internal_value(data)

    def validate_email(self, value):
        value = User.objects.normalize_email(value).casefold()
        if User.objects.filter(email=value).exists():
            raise ValidationError("يوجد حساب بهذا البريد الإلكتروني.")
        return value

    def validate_name(self, value):
        if User.objects.filter(name=value).exists():
            raise ValidationError("اسم المستخدم مستخدم بالفعل.")
        return value

    def validate_phone(self, value):
        if User.objects.filter(phone=value).exists():
            raise ValidationError("رقم الهاتف مستخدم بالفعل.")
        return value

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise ValidationError({"password_confirm": "كلمتا المرور غير متطابقتين."})
        candidate = User(name=attrs["name"], email=attrs["email"], full_name=attrs["full_name"], phone=attrs["phone"])
        try:
            password_validation.validate_password(attrs["password"], candidate)
        except DjangoValidationError as error:
            raise ValidationError({"password": list(error.messages)}) from error
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        password = validated_data.pop("password")
        try:
            with transaction.atomic():
                return User.objects.create_user(
                    password=password,
                    role=User.Role.AGENT,
                    email_verified=False,
                    **validated_data,
                )
        except IntegrityError as error:
            fields = {
                "name": validated_data.get("name"),
                "email": validated_data.get("email"),
                "phone": validated_data.get("phone"),
            }
            for field, value in fields.items():
                if User.objects.filter(**{field: value}).exists():
                    raise ValidationError({field: "القيمة مستخدمة بالفعل."}) from error
            raise ValidationError({"non_field_errors": "تعذر إنشاء الحساب. حاول مرة أخرى."}) from error


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("name", "full_name", "phone")


class PasswordChangeSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True, trim_whitespace=False)
    new_password = serializers.CharField(write_only=True, trim_whitespace=False)
    password_confirm = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        user = self.context["request"].user
        if not user.check_password(attrs["current_password"]):
            raise ValidationError({"current_password": "كلمة المرور الحالية غير صحيحة."})
        if attrs["new_password"] != attrs["password_confirm"]:
            raise ValidationError({"password_confirm": "كلمتا المرور غير متطابقتين."})
        try:
            password_validation.validate_password(attrs["new_password"], user)
        except DjangoValidationError as error:
            raise ValidationError({"new_password": list(error.messages)}) from error
        return attrs


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField(label="البريد الإلكتروني")


class AccountTokenSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()

    @staticmethod
    def get_user(data):
        try:
            user_id = force_str(urlsafe_base64_decode(data["uid"]))
            user = User.objects.get(pk=user_id, is_active=True)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return None
        return user


class VerifyEmailSerializer(AccountTokenSerializer):
    def validate(self, attrs):
        try:
            user_id = force_str(urlsafe_base64_decode(attrs["uid"]))
            user = User.objects.get(pk=user_id, is_active=True)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            raise ValidationError({"token": "رابط التحقق غير صالح أو منتهي."})
        if user.email_verified or not email_verification_token.check_token(user, attrs["token"]):
            raise ValidationError({"token": "رابط التحقق غير صالح أو منتهي."})
        attrs["user"] = user
        return attrs


class PasswordResetSerializer(AccountTokenSerializer):
    new_password = serializers.CharField(write_only=True, trim_whitespace=False)
    password_confirm = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        super().validate(attrs)
        user = self.get_user(attrs)
        if not user or not password_recovery_token.check_token(user, attrs["token"]):
            raise ValidationError({"token": "رابط استعادة كلمة المرور غير صالح أو منتهي."})
        if attrs["new_password"] != attrs["password_confirm"]:
            raise ValidationError({"password_confirm": "كلمتا المرور غير متطابقتين."})
        try:
            password_validation.validate_password(attrs["new_password"], user)
        except DjangoValidationError as error:
            raise ValidationError({"new_password": list(error.messages)}) from error
        attrs["user"] = user
        return attrs
