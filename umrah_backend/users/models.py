import uuid

from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models.functions import Lower

from .managers import UserManager, normalize_phone_number


class User(AbstractBaseUser, PermissionsMixin):
    class Role(models.TextChoices):
        ADMIN = "admin", "Admin"
        AGENT = "agent", "Agent"
        USER = "user", "User"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    full_name = models.CharField(max_length=180)
    email = models.EmailField(max_length=254, unique=True)
    phone_number = models.CharField(max_length=16, unique=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.USER)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    auth_version = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name", "phone_number"]

    class Meta:
        ordering = ["full_name", "email"]
        constraints = [
            models.UniqueConstraint(Lower("email"), name="users_email_ci_unique"),
            models.CheckConstraint(
                condition=models.Q(role__in=["admin", "agent", "user"]),
                name="users_role_valid",
            ),
        ]
        indexes = [models.Index(fields=["role", "is_active"], name="users_role_active_idx")]

    def clean(self):
        super().clean()
        if self.email:
            self.email = self.email.strip().casefold()
        if self.phone_number:
            self.phone_number = normalize_phone_number(self.phone_number)
        if self.role not in self.Role.values:
            raise ValidationError({"role": "Select a valid role."})
        if self.is_superuser and not self.is_staff:
            raise ValidationError({"is_staff": "Platform superusers must have staff access."})

    def save(self, *args, **kwargs):
        self.full_clean(exclude=["password"])
        return super().save(*args, **kwargs)

    def __str__(self):
        return self.full_name or self.email
