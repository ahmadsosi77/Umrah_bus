import re

from django.contrib.auth.base_user import BaseUserManager
from django.core.exceptions import ValidationError


def normalize_phone_number(value):
    value = (value or "").strip()
    if not value:
        raise ValidationError({"phone_number": "A phone number is required."})
    if re.search(r"[^0-9+() .-]", value):
        raise ValidationError({"phone_number": "Use digits and standard phone punctuation only."})
    normalized = re.sub(r"[() .-]", "", value)
    if normalized.count("+") > 1 or ("+" in normalized and not normalized.startswith("+")):
        raise ValidationError({"phone_number": "The plus sign is only allowed at the beginning."})
    digits = normalized[1:] if normalized.startswith("+") else normalized
    if not digits.isdigit() or not 7 <= len(digits) <= 15:
        raise ValidationError({"phone_number": "Enter a phone number containing 7 to 15 digits."})
    return normalized


class UserManager(BaseUserManager):
    use_in_migrations = True

    def normalize_email(self, email):
        return (email or "").strip().casefold()

    def _create_user(self, email, password, *, platform_admin, **extra_fields):
        if not email:
            raise ValueError("An email address is required.")
        from .models import User

        full_name = (extra_fields.get("full_name") or "").strip()
        if not full_name:
            raise ValidationError({"full_name": "A full name is required."})
        role = extra_fields.get("role", User.Role.USER)
        if role not in User.Role.values:
            raise ValidationError({"role": "Select a valid role."})
        if not platform_admin and (extra_fields.get("is_staff") or extra_fields.get("is_superuser")):
            raise ValueError("Business users cannot receive platform privileges.")

        extra_fields["full_name"] = full_name
        extra_fields["phone_number"] = normalize_phone_number(extra_fields.get("phone_number"))
        extra_fields["role"] = role
        user = self.model(email=self.normalize_email(email), **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.full_clean(exclude=["password"])
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, platform_admin=False, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        from .models import User

        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        if not extra_fields["is_staff"] or not extra_fields["is_superuser"]:
            raise ValueError("A platform superuser must be staff and superuser.")
        extra_fields["role"] = User.Role.ADMIN
        return self._create_user(email, password, platform_admin=True, **extra_fields)

    def get_by_natural_key(self, username):
        return self.get(email=self.normalize_email(username))
