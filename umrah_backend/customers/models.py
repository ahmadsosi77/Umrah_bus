import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from companies.models import Company


class Customer(models.Model):
    class Gender(models.TextChoices):
        FEMALE = "female", "أنثى"
        MALE = "male", "ذكر"
        UNSPECIFIED = "unspecified", "غير محدد"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.PROTECT, related_name="customers")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_customers",
    )
    agent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="managed_customers",
    )
    full_name = models.CharField(max_length=180)
    nationality = models.CharField(max_length=100, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=16, choices=Gender.choices, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(max_length=254, blank=True)
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["full_name", "created_at"]
        indexes = [
            models.Index(fields=["company", "agent", "is_active"], name="customers_company_agent_idx"),
            models.Index(fields=["company", "is_active"], name="customers_company_active_idx"),
        ]

    def clean(self):
        from django.utils import timezone

        self.full_name = self.full_name.strip()
        self.nationality = self.nationality.strip()
        self.phone = self.phone.strip()
        self.email = self.email.strip().casefold()
        if self.date_of_birth and self.date_of_birth > timezone.localdate():
            raise ValidationError({"date_of_birth": "لا يمكن أن يكون تاريخ الميلاد في المستقبل."})
        if self.agent_id and self.agent.role != "agent":
            raise ValidationError({"agent": "يجب أن يكون مالك العميل حساب وكيل."})
        if self.created_by_id and self.created_by.role == "agent" and self.agent_id != self.created_by_id:
            raise ValidationError({"agent": "يمكن للوكيل إنشاء سجلاته الخاصة فقط."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return self.full_name
