
from django.contrib import admin

from .models import Business, BusinessMembership, BusinessAssignment


class BusinessMembershipInline(admin.TabularInline):
    model = BusinessMembership
    extra = 1


class BusinessAssignmentInline(admin.TabularInline):
    model = BusinessAssignment
    fk_name = "business"
    extra = 1


@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "registration_number",
        "industry",
        "city",
        "country",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "industry",
        "country",
    )

    search_fields = (
        "name",
        "registration_number",
        "tax_number",
        "email",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    inlines = [
        BusinessMembershipInline,
        BusinessAssignmentInline,
    ]


@admin.register(BusinessMembership)
class BusinessMembershipAdmin(admin.ModelAdmin):
    list_display = (
        "business",
        "user",
        "role",
        "created_at",
    )

    list_filter = ("role",)
    search_fields = (
        "business__name",
        "user__username",
        "user__email",
    )


@admin.register(BusinessAssignment)
class BusinessAssignmentAdmin(admin.ModelAdmin):
    list_display = (
        "business",
        "employee",
        "assigned_by",
        "assigned_at",
    )

    search_fields = (
        "business__name",
        "employee__username",
    )
