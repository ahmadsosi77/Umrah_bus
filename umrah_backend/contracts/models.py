import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from companies.models import Company


class Contract(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.PROTECT, related_name="contracts")
    contract_number = models.CharField(max_length=80)
    title = models.CharField(max_length=180)
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_contracts",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-start_date", "contract_number"]
        constraints = [
            models.UniqueConstraint(fields=["company", "contract_number"], name="contracts_company_number_unique"),
        ]
        indexes = [
            models.Index(fields=["company", "is_active", "end_date"], name="ctr_co_act_end_idx"),
        ]

    def clean(self):
        self.contract_number = self.contract_number.strip()
        self.title = self.title.strip()
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({"end_date": "يجب ألا يسبق تاريخ الانتهاء تاريخ البدء."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.contract_number} — {self.company.name}"
