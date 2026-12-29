
from django.contrib import admin
from .models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "business",
        "status",
        "priority",
        "assigned_to",
        "start_date",
        "due_date",
    )

    list_filter = (
        "status",
        "priority",
        "created_at",
    )

    search_fields = (
        "name",
        "description",
        "business__name",
        "assigned_to__username",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = ("-created_at",)
