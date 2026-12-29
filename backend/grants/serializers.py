
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import GrantCall, GrantApplication


class GrantCallSerializer(serializers.ModelSerializer):
    created_by_username = serializers.CharField(
        source="created_by.username",
        read_only=True,
    )

    class Meta:
        model = GrantCall
        fields = "__all__"
        read_only_fields = [
            "id",
            "created_by",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        instance = self.instance or GrantCall()

        for field, value in attrs.items():
            setattr(instance, field, value)

        try:
            instance.clean()
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.messages)

        return attrs


class GrantApplicationSerializer(serializers.ModelSerializer):
    created_by_username = serializers.CharField(
        source="created_by.username",
        read_only=True,
    )
    assigned_to_username = serializers.CharField(
        source="assigned_to.username",
        read_only=True,
    )
    grant_title = serializers.CharField(
        source="grant_call.title",
        read_only=True,
    )
    business_name = serializers.CharField(
        source="business.name",
        read_only=True,
    )

    class Meta:
        model = GrantApplication
        fields = "__all__"
        read_only_fields = [
            "id",
            "created_by",
            "created_at",
            "updated_at",
            "submitted_at",
        ]

    def validate(self, attrs):
        instance = self.instance or GrantApplication()

        for field, value in attrs.items():
            setattr(instance, field, value)

        try:
            instance.clean()
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.messages)

        duplicate = GrantApplication.objects.filter(
            grant_call=instance.grant_call,
            business=instance.business,
        )

        if instance.pk:
            duplicate = duplicate.exclude(pk=instance.pk)

        if duplicate.exists():
            raise serializers.ValidationError(
                "This business already has an application for this grant."
            )

        return attrs
