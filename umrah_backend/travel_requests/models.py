import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from companies.models import Company
from contracts.models import Contract
from customers.models import Customer


class TravelRequest(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "مسودة"
        SUBMITTED = "submitted", "مقدّم"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    request_number = models.CharField(max_length=40, unique=True, editable=False)
    company = models.ForeignKey(Company, on_delete=models.PROTECT, related_name="travel_requests")
    agent = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="travel_requests")
    contract = models.ForeignKey(Contract, on_delete=models.PROTECT, null=True, blank=True, related_name="travel_requests")
    departure_date = models.DateField(null=True, blank=True)
    return_date = models.DateField(null=True, blank=True)
    hotel_name = models.CharField(max_length=180, blank=True)
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.DRAFT)
    submitted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["company", "status", "created_at"], name="tr_co_status_created_idx")]

    def clean(self):
        if self.contract_id and self.company_id and self.contract.company_id != self.company_id:
            raise ValidationError({"contract": "يجب اختيار عقد تابع للشركة نفسها."})
        if self.return_date and self.departure_date and self.return_date < self.departure_date:
            raise ValidationError({"return_date": "يجب ألا يسبق تاريخ العودة تاريخ السفر."})

    def save(self, *args, **kwargs):
        if not self.request_number:
            self.request_number = f"UB-{uuid.uuid4().hex.upper()}"
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return self.request_number


class TravelRequestCustomer(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    travel_request = models.ForeignKey(TravelRequest, on_delete=models.PROTECT, related_name="travelers")
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="request_links")
    passport = models.ForeignKey("passports.Passport", on_delete=models.PROTECT, null=True, blank=True, related_name="travel_request_links")
    passport_document = models.ForeignKey("passports.PassportDocument", on_delete=models.PROTECT, null=True, blank=True, related_name="travel_request_links")
    snapshot = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["created_at"]
        constraints = [models.UniqueConstraint(fields=["travel_request", "customer"], name="tr_request_customer_unique")]

    def clean(self):
        if self.travel_request_id and self.customer_id:
            request = self.travel_request
            customer = self.customer
            if customer.company_id != request.company_id:
                raise ValidationError({"customer": "المسافر لا يتبع للشركة المحددة."})
            if request.agent_id != customer.agent_id and customer.agent_id is not None:
                raise ValidationError({"customer": "المسافر لا يتبع لهذا الوكيل."})
            if self.passport_id and (self.passport.customer_id != self.customer_id or self.passport.company_id != request.company_id):
                raise ValidationError({"passport": "جواز السفر لا يتبع لهذا المسافر والشركة."})
            if self.passport_document_id and self.passport_document.passport_id != self.passport_id:
                raise ValidationError({"passport_document": "المستند لا يتبع لجواز السفر المحدد."})

    def save(self, *args, **kwargs):
        if self.travel_request_id and self.travel_request.status != TravelRequest.Status.DRAFT and self.pk:
            old = type(self).objects.filter(pk=self.pk).first()
            if old and (old.travel_request_id != self.travel_request_id or old.customer_id != self.customer_id or old.passport_id != self.passport_id or old.passport_document_id != self.passport_document_id or old.snapshot != self.snapshot):
                raise ValidationError("لا يمكن تعديل مسافري طلب مقدّم.")
        self.full_clean()
        return super().save(*args, **kwargs)
