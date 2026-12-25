from rest_framework import serializers

from .models import AgentMembership, Company


class CompanyDiscoverySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ("id", "name", "code")
        read_only_fields = fields


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = (
            "id", "name", "code", "email", "phone", "address", "description", "is_active", "created_at", "updated_at",
        )
        read_only_fields = ("id", "code", "is_active", "created_at", "updated_at")


class AgentMembershipSerializer(serializers.ModelSerializer):
    company = CompanyDiscoverySerializer(read_only=True)

    class Meta:
        model = AgentMembership
        fields = ("id", "company", "status", "requested_at", "reviewed_at", "rejection_reason")
        read_only_fields = fields
