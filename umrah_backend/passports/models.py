import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models

from companies.models import Company
from customers.models import Customer
from .storage import private_passport_storage


def passport_document_path(instance, filename):
    extension = "png" if instance.content_type == "image/png" else "jpg"
    return f"passports/{instance.passport_id}/{uuid.uuid4().hex}.{extension}"


class Passport(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.PROTECT, related_name="passports")
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="passports")
    passport_number = models.CharField(max_length=40, blank=True)
    issuing_country = models.CharField(max_length=100, blank=True)
    nationality = models.CharField(max_length=100, blank=True)
    issue_date = models.DateField(null=True, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_passports")
    current_document = models.ForeignKey("PassportDocument", on_delete=models.PROTECT, null=True, blank=True, related_name="current_for_passports")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [models.UniqueConstraint(fields=["company", "issuing_country", "passport_number"], condition=~models.Q(passport_number=""), name="passport_company_issuer_number_unique")]
        indexes = [models.Index(fields=["company", "customer"], name="passport_company_customer_idx")]

    def clean(self):
        self.passport_number = self.passport_number.strip().upper()
        self.issuing_country = self.issuing_country.strip().upper()
        if self.company_id and self.customer_id and self.customer.company_id != self.company_id:
            raise ValidationError({"customer": "يجب أن يتبع المسافر للشركة نفسها."})
        if self.issue_date and self.expiry_date and self.expiry_date < self.issue_date:
            raise ValidationError({"expiry_date": "يجب ألا يسبق تاريخ الانتهاء تاريخ الإصدار."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.customer.full_name} — {self.issuing_country}"


class PassportDocument(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    passport = models.ForeignKey(Passport, on_delete=models.PROTECT, related_name="documents")
    private_file = models.FileField(storage=private_passport_storage, upload_to=passport_document_path, validators=[FileExtensionValidator(["jpg", "jpeg", "png"])])
    original_filename = models.CharField(max_length=255)
    content_type = models.CharField(max_length=50)
    file_size = models.PositiveIntegerField()
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="uploaded_passport_documents")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Passport document {self.pk}"
