from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import Activity


class ActivitySerializer(serializers.ModelSerializer):
    assigned_to_username = serializers.CharField(
        source="assigned_to.username",
        read_only=True,
    )
    created_by_username = serializers.CharField(
        source="created_by.username",
        read_only=True,
    )

    class Meta:
        model = Activity
        fields = [
            "id",
            "activity_type",
            "title",
            "description",
            "status",
            "due_date",
            "completed_at",
            "assigned_to",
            "assigned_to_username",
            "business",
            "contact",
            "lead",
            "created_by",
            "created_by_username",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "completed_at",
            "created_by",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        instance = self.instance or Activity()

        for field, value in attrs.items():
            setattr(instance, field, value)

        try:
            instance.clean()
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.messages)

        return attrs