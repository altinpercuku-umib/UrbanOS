from rest_framework import serializers
from .models import Lead


class LeadSerializer(serializers.ModelSerializer):
    assigned_to_username = serializers.CharField(
        source="assigned_to.username",
        read_only=True,
    )

    created_by_username = serializers.CharField(
        source="created_by.username",
        read_only=True,
    )

    class Meta:
        model = Lead
        fields = [
            "id",
            "first_name",
            "last_name",
            "email",
            "phone_number",
            "company_name",
            "source",
            "status",
            "notes",
            "assigned_to",
            "assigned_to_username",
            "converted_contact",
            "created_by",
            "created_by_username",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "converted_contact",
            "created_by",
            "created_at",
            "updated_at",
        ]

    def validate_assigned_to(self, user):
        if user is None:
            return user

        from accounts.models import User

        allowed_roles = [
            User.Role.EMPLOYEE,
            User.Role.ADMIN,
            User.Role.SUPER_ADMIN,
        ]

        if user.role not in allowed_roles:
            raise serializers.ValidationError(
                "Leads can only be assigned to employees or administrators."
            )

        if not user.is_active:
            raise serializers.ValidationError(
                "Cannot assign leads to inactive users."
            )

        if user.approval_status != User.ApprovalStatus.APPROVED:
            raise serializers.ValidationError(
                "Cannot assign leads to unapproved users."
            )

        return user