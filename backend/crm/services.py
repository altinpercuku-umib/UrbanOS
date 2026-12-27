from django.core.exceptions import ValidationError
from django.db import transaction

from accounts.models import User
from businesses.models import Business
from .models import Lead, Contact


@transaction.atomic
def convert_lead_to_contact(lead_id, business, user):
    if not isinstance(business, Business) or not Business.objects.filter(
        pk=business.pk
    ).exists():
        raise ValidationError("A valid business is required.")

    if not isinstance(user, User):
        raise ValidationError("A valid user is required.")

    if not user.is_active or user.approval_status != User.ApprovalStatus.APPROVED:
        raise ValidationError("The user is not authorized to perform this action.")

    if user.role not in [
        User.Role.EMPLOYEE,
        User.Role.ADMIN,
        User.Role.SUPER_ADMIN,
    ]:
        raise ValidationError("Only employees and administrators can convert leads.")

    lead = Lead.objects.select_for_update().get(id=lead_id)

    if lead.status == Lead.Status.CONVERTED:
        raise ValidationError("This lead has already been converted.")

    if lead.status != Lead.Status.QUALIFIED:
        raise ValidationError("Only qualified leads can be converted.")

    contact = Contact.objects.create(
        business=business,
        first_name=lead.first_name,
        last_name=lead.last_name,
        email=lead.email,
        phone_number=lead.phone_number,
        created_by=user,
    )

    lead.converted_contact = contact
    lead.status = Lead.Status.CONVERTED
    lead.save(update_fields=[
        "converted_contact",
        "status",
        "updated_at",
    ])

    return contact