from django.utils import timezone
from rest_framework import serializers

from .models import TravelRequest, TravelRequestCustomer


class TravelRequestSerializer(serializers.ModelSerializer):
    agent_name = serializers.CharField(source="agent.full_name", read_only=True, default=None)
    traveler_count = serializers.IntegerField(source="travelers.count", read_only=True)
    submission_readiness = serializers.SerializerMethodField()

    class Meta:
        model = TravelRequest
        fields = ("id", "request_number", "company", "agent", "agent_name", "contract", "departure_date", "return_date", "hotel_name", "notes", "status", "submitted_at", "traveler_count", "submission_readiness", "created_at", "updated_at")
        read_only_fields = ("id", "request_number", "company", "agent", "agent_name", "status", "submitted_at", "traveler_count", "submission_readiness", "created_at", "updated_at")

    def get_submission_readiness(self, obj) -> dict:
        missing = []
        if not obj.contract_id: missing.append("contract")
        if not obj.departure_date: missing.append("departure_date")
        if not obj.return_date: missing.append("return_date")
        if obj.departure_date and obj.return_date and obj.return_date < obj.departure_date: missing.append("travel_period")
        if not obj.travelers.exists(): missing.append("travelers")
        elif obj.travelers.filter(passport__isnull=True).exists() or obj.travelers.filter(passport_document__isnull=True).exists(): missing.append("passport_documents")
        return {"ready": not missing, "missing": missing}


class TravelRequestWriteSerializer(serializers.Serializer):
    company_id = serializers.UUIDField(required=False, write_only=True)
    contract_id = serializers.UUIDField(required=False, allow_null=True, write_only=True)
    departure_date = serializers.DateField(required=False, allow_null=True)
    return_date = serializers.DateField(required=False, allow_null=True)
    hotel_name = serializers.CharField(max_length=180, required=False, allow_blank=True)
    notes = serializers.CharField(required=False, allow_blank=True)

    def to_internal_value(self, data):
        allowed = {"company_id", "contract_id", "departure_date", "return_date", "hotel_name", "notes"}
        extra = set(data.keys()) - allowed
        if extra: raise serializers.ValidationError({key: "هذا الحقل غير مسموح." for key in sorted(extra)})
        return super().to_internal_value(data)

    def validate(self, attrs):
        start = attrs.get("departure_date", getattr(self.instance, "departure_date", None))
        end = attrs.get("return_date", getattr(self.instance, "return_date", None))
        if start and end and end < start:
            raise serializers.ValidationError({"return_date": "يجب ألا يسبق تاريخ العودة تاريخ السفر."})
        return attrs


class AddCustomerSerializer(serializers.Serializer):
    customer_id = serializers.UUIDField()
