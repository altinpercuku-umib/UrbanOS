
from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError


class Business(models.Model):

    class Status(models.TextChoices):
        PROSPECT = "PROSPECT", "Prospect"
        ACTIVE = "ACTIVE", "Active"
        INACTIVE = "INACTIVE", "Inactive"
        ARCHIVED = "ARCHIVED", "Archived"

    name = models.CharField(max_length=255)

    registration_number = models.CharField(
        max_length=100,
        unique=True,
        blank=True,
        null=True,
    )

    tax_number = models.CharField(max_length=100, blank=True)
    industry = models.CharField(max_length=150, blank=True)
    description = models.TextField(blank=True)

    country = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)
    street_address = models.CharField(max_length=255, blank=True)
    postal_code = models.CharField(max_length=30, blank=True)

    email = models.EmailField(blank=True)
    phone_number = models.CharField(max_length=30, blank=True)
    website = models.URLField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PROSPECT,
    )

    created_by = models.ForeignKey(
            settings.AUTH_USER_MODEL,
            on_delete=models.PROTECT,
            related_name="created_businesses",
            null=True,
            blank=True,
        )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class BusinessMembership(models.Model):

    class MembershipRole(models.TextChoices):
        OWNER = "OWNER", "Owner"
        CONTACT = "CONTACT", "Contact"

    business = models.ForeignKey(
        Business,
        on_delete=models.CASCADE,
        related_name="memberships",
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="business_memberships",
    )

    role = models.CharField(
        max_length=20,
        choices=MembershipRole.choices,
        default=MembershipRole.CONTACT,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        super().clean()

        if self.user.role != "CLIENT":
            raise ValidationError(
                "Only client users can become business members."
            )

        if self.user.approval_status != "APPROVED":
            raise ValidationError(
                "Only approved users can become business members."
            )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["business", "user"],
                name="unique_business_membership",
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.business}"


class BusinessAssignment(models.Model):

    business = models.ForeignKey(
        Business,
        on_delete=models.CASCADE,
        related_name="assignments",
    )

    employee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="business_assignments",
    )

    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_business_assignments",
    )

    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["business", "employee"],
                name="unique_business_employee_assignment",
            )
        ]

    def clean(self):
        super().clean()

        if self.employee.role not in ["EMPLOYEE", "ADMIN", "SUPER_ADMIN"]:
            raise ValidationError(
                "Only employees and administrators can be assigned to businesses."
            )

        if self.assigned_by.role not in ["ADMIN", "SUPER_ADMIN"]:
            raise ValidationError(
                "Only administrators can assign employees."
            )
        
        if self.employee.approval_status != "APPROVED":
            raise ValidationError(
                "Only approved users can be assigned to businesses."
            )

        if not self.employee.is_active or not self.assigned_by.is_active:
            raise ValidationError(
                "Inactive users cannot participate in business assignments."
            )
    
    def __str__(self):
        return f"{self.employee} → {self.business}"
