from django.utils import timezone
from rest_framework import serializers
from drf_spectacular.utils import OpenApiTypes, extend_schema_field

from .models import Contract


class ContractSerializer(serializers.ModelSerializer):
    eligible = serializers.SerializerMethodField()

    class Meta:
        model = Contract
        fields = (
            "id", "company", "contract_number", "title", "start_date", "end_date", "is_active", "notes",
            "created_at", "updated_at", "eligible",
        )
        read_only_fields = ("id", "company", "created_at", "updated_at", "eligible")

    @extend_schema_field(OpenApiTypes.BOOL)
    def get_eligible(self, contract):
        request = self.context.get("request")
        params = getattr(request, "query_params", {})
        dep = params.get("departure_date")
        ret = params.get("return_date")
        valid = contract.is_active and contract.end_date >= timezone.localdate()
        if dep:
            valid = valid and contract.start_date.isoformat() <= dep
        if ret:
            valid = valid and contract.end_date.isoformat() >= ret
        return valid


class AgentContractSerializer(serializers.ModelSerializer):
    eligible = serializers.SerializerMethodField()

    class Meta:
        model = Contract
        fields = ("id", "company", "contract_number", "title", "start_date", "end_date", "is_active", "eligible")
        read_only_fields = fields

    @extend_schema_field(OpenApiTypes.BOOL)
    def get_eligible(self, contract):
        request = self.context.get("request")
        params = getattr(request, "query_params", {})
        departure = params.get("departure_date")
        returning = params.get("return_date")
        eligible = contract.is_active and contract.end_date >= timezone.localdate()
        if departure:
            eligible = eligible and contract.start_date.isoformat() <= departure
        if returning:
            eligible = eligible and contract.end_date.isoformat() >= returning
        return eligible


class ContractWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contract
        fields = ("contract_number", "title", "start_date", "end_date", "notes")

    def to_internal_value(self, data):
        allowed = {"contract_number", "title", "start_date", "end_date", "notes"}
        forbidden = set(data.keys()) - allowed
        if forbidden:
            raise serializers.ValidationError({key: "هذا الحقل غير مسموح." for key in sorted(forbidden)})
        return super().to_internal_value(data)

    def validate(self, attrs):
        start = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end = attrs.get("end_date", getattr(self.instance, "end_date", None))
        if start and end and end < start:
            raise serializers.ValidationError({"end_date": "يجب ألا يسبق تاريخ الانتهاء تاريخ البدء."})
        return attrs
