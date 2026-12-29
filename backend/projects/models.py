
from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError

from accounts.models import User
from businesses.models import Business


class Project(models.Model):

    class Status(models.TextChoices):
        PLANNED = "PLANNED", "Planned"
        ACTIVE = "ACTIVE", "Active"
        ON_HOLD = "ON_HOLD", "On Hold"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    class Priority(models.TextChoices):
        LOW = "LOW", "Low"
        MEDIUM = "MEDIUM", "Medium"
        HIGH = "HIGH", "High"
        URGENT = "URGENT", "Urgent"

    business = models.ForeignKey(
        Business,
        on_delete=models.PROTECT,
        related_name="projects",
    )

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PLANNED,
    )

    priority = models.CharField(
        max_length=20,
        choices=Priority.choices,
        default=Priority.MEDIUM,
    )

    start_date = models.DateField(null=True, blank=True)
    due_date = models.DateField(null=True, blank=True)

    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="assigned_projects",
        null=True,
        blank=True,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_projects",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        super().clean()

        if self.start_date and self.due_date:
            if self.due_date < self.start_date:
                raise ValidationError(
                    "The project deadline cannot be before its start date."
                )

        if self.assigned_to:
            allowed_roles = [
                User.Role.EMPLOYEE,
                User.Role.ADMIN,
                User.Role.SUPER_ADMIN,
            ]

            if self.assigned_to.role not in allowed_roles:
                raise ValidationError(
                    "Projects can only be assigned to staff members."
                )

            if not self.assigned_to.is_active:
                raise ValidationError(
                    "Projects cannot be assigned to inactive users."
                )

            if (
                self.assigned_to.approval_status
                != User.ApprovalStatus.APPROVED
            ):
                raise ValidationError(
                    "Projects can only be assigned to approved users."
                )

    def __str__(self):
        return f"{self.name} - {self.business.name}"
