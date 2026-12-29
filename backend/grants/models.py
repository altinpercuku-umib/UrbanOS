
from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db.models import Q

from accounts.models import User
from businesses.models import Business


class GrantCall(models.Model):

    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        CLOSED = "CLOSED", "Closed"
        ARCHIVED = "ARCHIVED", "Archived"

    title = models.CharField(max_length=255)
    description = models.TextField()
    eligibility_criteria = models.TextField(blank=True)

    funding_min = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )
    funding_max = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )
    currency = models.CharField(max_length=3, default="EUR")

    open_date = models.DateField()
    deadline = models.DateField()

    source_url = models.URLField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.OPEN,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_grant_calls",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        super().clean()

        if self.open_date and self.deadline:
            if self.deadline < self.open_date:
                raise ValidationError(
                    "The grant deadline cannot be before its opening date."
                )

        if self.funding_min is not None and self.funding_max is not None:
            if self.funding_min > self.funding_max:
                raise ValidationError(
                    "Minimum funding cannot exceed maximum funding."
                )

    def __str__(self):
        return self.title


class GrantApplication(models.Model):

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SUBMITTED = "SUBMITTED", "Submitted"
        UNDER_REVIEW = "UNDER_REVIEW", "Under Review"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"
        WITHDRAWN = "WITHDRAWN", "Withdrawn"

    grant_call = models.ForeignKey(
        GrantCall,
        on_delete=models.PROTECT,
        related_name="applications",
    )
    business = models.ForeignKey(
        Business,
        on_delete=models.PROTECT,
        related_name="grant_applications",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
    )

    requested_amount = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )
    notes = models.TextField(blank=True)

    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="assigned_grant_applications",
        null=True,
        blank=True,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_grant_applications",
    )

    submitted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["grant_call", "business"],
                name="unique_business_grant_application",
            ),
            models.CheckConstraint(
                condition=Q(requested_amount__isnull=True)
                | Q(requested_amount__gte=0),
                name="grant_requested_amount_nonnegative",
            ),
        ]

    def clean(self):
        super().clean()

        if self.assigned_to:
            allowed_roles = [
                User.Role.EMPLOYEE,
                User.Role.ADMIN,
                User.Role.SUPER_ADMIN,
            ]

            if self.assigned_to.role not in allowed_roles:
                raise ValidationError(
                    "Grant applications can only be assigned to staff."
                )

            if not self.assigned_to.is_active:
                raise ValidationError(
                    "Cannot assign applications to inactive users."
                )

            if (
                self.assigned_to.approval_status
                != User.ApprovalStatus.APPROVED
            ):
                raise ValidationError(
                    "Applications can only be assigned to approved users."
                )

    def __str__(self):
        return f"{self.business.name} - {self.grant_call.title}"
