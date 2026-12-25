from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field

from .models import AgentMembership


class MembershipManagementSerializer(serializers.ModelSerializer):
    agent = serializers.SerializerMethodField()

    class Meta:
        model = AgentMembership
        fields = ("id", "agent", "status", "requested_at", "reviewed_at", "reviewed_by", "rejection_reason")
        read_only_fields = fields

    @extend_schema_field({
        "type": "object",
        "properties": {
            "id": {"type": "string", "format": "uuid"},
            "name": {"type": "string"},
            "full_name": {"type": "string"},
            "email": {"type": "string", "format": "email"},
            "phone": {"type": "string"},
        },
    })
    def get_agent(self, membership):
        return {
            "id": str(membership.agent_id),
            "name": membership.agent.name,
            "full_name": membership.agent.full_name,
            "email": membership.agent.email,
            "phone": membership.agent.phone,
        }


class RejectMembershipSerializer(serializers.Serializer):
    reason = serializers.CharField(max_length=500, trim_whitespace=True, label="سبب الرفض")


class EmptyActionSerializer(serializers.Serializer):
    pass
