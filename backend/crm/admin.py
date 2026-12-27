from django.contrib import admin
from .models import Contact, Lead


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = (
        "first_name",
        "last_name",
        "business",
        "email",
        "phone_number",
        "contact_type",
        "is_primary",
        "is_active",
    )

    list_filter = (
        "contact_type",
        "is_primary",
        "is_active",
    )

    search_fields = (
        "first_name",
        "last_name",
        "email",
        "business__name",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = (
        "first_name",
        "last_name",
        "company_name",
        "email",
        "status",
        "assigned_to",
        "created_at",
    )

    list_filter = ("status", "source")

    search_fields = (
        "first_name",
        "last_name",
        "company_name",
        "email",
    )

    readonly_fields = ("created_at", "updated_at")