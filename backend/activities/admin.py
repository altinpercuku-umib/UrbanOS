from django.contrib import admin
from .models import Activity


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "activity_type",
        "status",
        "assigned_to",
        "business",
        "due_date",
        "created_at",
    )

    list_filter = (
        "activity_type",
        "status",
        "created_at",
    )

    search_fields = (
        "title",
        "description",
        "business__name",
        "assigned_to__username",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = ("-created_at",)