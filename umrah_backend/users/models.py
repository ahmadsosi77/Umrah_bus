import re
import uuid

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.core.exceptions import ValidationError
from django.db import models


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, name, email, phone, password, *, platform_admin, **extra_fields):
        if not name or not name.strip():
            raise ValueError("A username is required.")
        if not email:
            raise ValueError("An email address is required.")
        if not phone:
            raise ValueError("A phone number is required.")

        name = name.strip()
        email = self.normalize_email(email).casefold()
        phone = re.sub(r"[() .-]", "", phone.strip())
        role = extra_fields.get("role", User.Role.USER)
        if role not in User.Role.values:
            raise ValidationError({"role": "Select a valid role."})
        if not platform_admin and (extra_fields.get("is_staff") or extra_fields.get("is_superuser")):
            raise ValueError("Use create_superuser for Django platform privileges.")

        user = self.model(name=name, email=email, phone=phone, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_user(self, name, email, phone, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(name, email, phone, password, platform_admin=False, **extra_fields)

    def create_superuser(self, name, email, phone, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        if not extra_fields["is_staff"] or not extra_fields["is_superuser"]:
            raise ValueError("A platform superuser must be staff and superuser.")
        extra_fields["role"] = User.Role.ADMIN
        return self._create_user(name, email, phone, password, platform_admin=True, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    class Role(models.TextChoices):
        ADMIN = "admin", "Admin"
        AGENT = "agent", "Agent"
        USER = "user", "User"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=150, unique=True)
    full_name = models.CharField(max_length=180)
    email = models.EmailField(max_length=254, unique=True)
    phone = models.CharField(max_length=20, unique=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.USER)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)
    email_verified = models.BooleanField(default=True)
    email_verification_nonce = models.UUIDField(default=uuid.uuid4, editable=False)
    password_reset_nonce = models.UUIDField(default=uuid.uuid4, editable=False)

    objects = UserManager()
    USERNAME_FIELD = "name"
    REQUIRED_FIELDS = ["full_name", "email", "phone"]

    class Meta:
        ordering = ["name"]

    def clean(self):
        super().clean()
        self.name = self.name.strip()
        self.email = self.email.strip().casefold()
        self.phone = re.sub(r"[() .-]", "", self.phone.strip())
        if self.role not in self.Role.values:
            raise ValidationError({"role": "Select a valid role."})

    def save(self, *args, **kwargs):
        self.full_clean(exclude=["password"])
        return super().save(*args, **kwargs)

    def __str__(self):
        return self.name
