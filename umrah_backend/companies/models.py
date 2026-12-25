import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Company(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=180)
    code = models.SlugField(max_length=32, unique=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    address = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def clean(self):
        self.name = self.name.strip()
        self.code = self.code.strip().lower()

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class CompanyStaff(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.PROTECT, related_name="staff")
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="company_staff")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["company__name", "user__name"]
        indexes = [models.Index(fields=["company", "is_active"], name="companies_staff_active_idx")]

    def clean(self):
        if self.user_id and self.user.role not in {"admin", "user"}:
            raise ValidationError({"user": "Only company administrators and employees can be assigned to a company."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.name} — {self.company.name}"


class AgentMembership(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "قيد الانتظار"
        APPROVED = "approved", "مقبول"
        REJECTED = "rejected", "مرفوض"
        SUSPENDED = "suspended", "موقوف"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.PROTECT, related_name="agent_memberships")
    agent = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="agent_memberships")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    requested_at = models.DateTimeField(default=timezone.now)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_agent_memberships",
    )
    rejection_reason = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-requested_at"]
        constraints = [
            models.UniqueConstraint(fields=["company", "agent"], name="companies_membership_company_agent_unique"),
        ]
        indexes = [
            models.Index(fields=["company", "status", "requested_at"], name="cmp_mship_review_idx"),
            models.Index(fields=["agent", "status"], name="cmp_mship_agent_state_idx"),
        ]

    def clean(self):
        if self.agent_id and self.agent.role != "agent":
            raise ValidationError({"agent": "Only agent accounts can request company membership."})
        if self.reviewed_by_id and not self.reviewed_by.is_superuser:
            staff = getattr(self.reviewed_by, "company_staff", None)
            if not staff or not staff.is_active or staff.company_id != self.company_id or self.reviewed_by.role != "admin":
                raise ValidationError({"reviewed_by": "The reviewer must administer this company."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.agent.name} — {self.company.name} ({self.status})"
