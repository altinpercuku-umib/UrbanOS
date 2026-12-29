
from django.contrib import admin
from .models import GrantCall, GrantApplication


@admin.register(GrantCall)
class GrantCallAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "status",
        "funding_min",
        "funding_max",
        "open_date",
        "deadline",
    )
    list_filter = ("status", "currency")
    search_fields = ("title", "description")
    ordering = ("-created_at",)


@admin.register(GrantApplication)
class GrantApplicationAdmin(admin.ModelAdmin):
    list_display = (
        "grant_call",
        "business",
        "status",
        "requested_amount",
        "assigned_to",
        "created_at",
    )
    list_filter = ("status", "grant_call")
    search_fields = (
        "grant_call__title",
        "business__name",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
        "submitted_at",
    )
