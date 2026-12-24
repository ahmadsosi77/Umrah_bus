from rest_framework import serializers

from .models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "name",
            "full_name",
            "email",
            "phone",
            "role",
            "is_active",
            "date_joined",
        )
        read_only_fields = fields
