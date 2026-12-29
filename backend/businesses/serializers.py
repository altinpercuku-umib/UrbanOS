
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import Business


class BusinessSerializer(serializers.ModelSerializer):
    created_by_username = serializers.CharField(
        source="created_by.username",
        read_only=True,
    )

    class Meta:
        model = Business
        fields = "__all__"
        read_only_fields = [
            "id",
            "created_by",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        instance = self.instance or Business()

        for field, value in attrs.items():
            setattr(instance, field, value)

        try:
            instance.full_clean(
                exclude=["created_by"],
                validate_unique=False,
            )
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.message_dict)

        return attrs
