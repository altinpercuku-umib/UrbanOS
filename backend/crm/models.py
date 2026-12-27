from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from accounts.models import User

from businesses.models import Business


class Contact(models.Model):

    class ContactType(models.TextChoices):
        GENERAL = "GENERAL", "General"
        OWNER = "OWNER", "Owner"
        MANAGER = "MANAGER", "Manager"
        EMPLOYEE = "EMPLOYEE", "Employee"
        DECISION_MAKER = "DECISION_MAKER", "Decision Maker"

    business = models.ForeignKey(
        Business,
        on_delete=models.PROTECT,
        related_name="contacts",
    )

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    email = models.EmailField(blank=True)
    phone_number = models.CharField(max_length=30, blank=True)

    position = models.CharField(max_length=150, blank=True)

    contact_type = models.CharField(
        max_length=30,
        choices=ContactType.choices,
        default=ContactType.GENERAL,
    )

    notes = models.TextField(blank=True)

    is_primary = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_contacts",
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.business.name}"


class Lead(models.Model):

    class Status(models.TextChoices):
        NEW = "NEW", "New"
        CONTACTED = "CONTACTED", "Contacted"
        QUALIFIED = "QUALIFIED", "Qualified"
        UNQUALIFIED = "UNQUALIFIED", "Unqualified"
        CONVERTED = "CONVERTED", "Converted"

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    email = models.EmailField(blank=True)
    phone_number = models.CharField(max_length=30, blank=True)

    company_name = models.CharField(max_length=255, blank=True)

    source = models.CharField(max_length=100, blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
    )

    notes = models.TextField(blank=True)

    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="assigned_leads",
        null=True,
        blank=True,
    )
    converted_contact = models.OneToOneField(
    Contact,
    on_delete=models.PROTECT,
    related_name="converted_from_lead",
    null=True,
    blank=True,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_leads",
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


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
                    "Leads can only be assigned to employees or administrators."
                )

            if not self.assigned_to.is_active:
                raise ValidationError(
                    "Leads cannot be assigned to inactive users."
                )

            if self.assigned_to.approval_status != User.ApprovalStatus.APPROVED:
                raise ValidationError(
                    "Leads can only be assigned to approved users."
                )
    def __str__(self):
        return f"{self.first_name} {self.last_name}"