
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class UrbanOSUserAdmin(UserAdmin):

    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "role",
        "approval_status",
        "is_active",
    )

    list_filter = (
        "role",
        "approval_status",
        "is_active",
        "is_staff",
    )

    search_fields = (
        "username",
        "email",
        "first_name",
        "last_name",
        "phone_number",
    )

    ordering = ("-date_joined",)

    fieldsets = UserAdmin.fieldsets + (
        (
            "UrbanOS Information",
            {
                "fields": (
                    "role",
                    "approval_status",
                    "phone_number",
                )
            },
        ),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "UrbanOS Information",
            {
                "fields": (
                    "email",
                    "role",
                    "approval_status",
                    "phone_number",
                )
            },
        ),
    )
