from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError

from businesses.models import Business
from crm.models import Contact, Lead


class Activity(models.Model):

    class ActivityType(models.TextChoices):
        TASK = "TASK", "Task"
        MEETING = "MEETING", "Meeting"
        CALL = "CALL", "Call"
        EMAIL = "EMAIL", "Email"
        NOTE = "NOTE", "Note"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    activity_type = models.CharField(
        max_length=20,
        choices=ActivityType.choices,
        default=ActivityType.TASK,
    )

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )

    due_date = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="assigned_activities",
        null=True,
        blank=True,
    )

    business = models.ForeignKey(
        Business,
        on_delete=models.PROTECT,
        related_name="activities",
        null=True,
        blank=True,
    )

    contact = models.ForeignKey(
        Contact,
        on_delete=models.PROTECT,
        related_name="activities",
        null=True,
        blank=True,
    )

    lead = models.ForeignKey(
        Lead,
        on_delete=models.PROTECT,
        related_name="activities",
        null=True,
        blank=True,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_activities",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        super().clean()
        if self.assigned_to:
            from accounts.models import User

            allowed_roles = [
                User.Role.EMPLOYEE,
                User.Role.ADMIN,
                User.Role.SUPER_ADMIN,
            ]

            if self.assigned_to.role not in allowed_roles:
                raise ValidationError(
                    "Activities can only be assigned to employees or administrators."
                )

            if not self.assigned_to.is_active:
                raise ValidationError(
                    "Activities cannot be assigned to inactive users."
                )

            if self.assigned_to.approval_status != User.ApprovalStatus.APPROVED:
                raise ValidationError(
                    "Activities can only be assigned to approved users."
                )

        if not any([self.business, self.contact, self.lead]):
            raise ValidationError(
                "An activity must be linked to a business, contact, or lead."
            )

        if self.contact and self.business:
            if self.contact.business_id != self.business_id:
                raise ValidationError(
                    "The contact must belong to the selected business."
                )

        if self.contact and self.lead:
            if self.lead.converted_contact_id != self.contact_id:
                raise ValidationError(
                    "The contact must be the one converted from this lead."
                )

    def __str__(self):
        return self.title