from django.test import TestCase
from django.core.exceptions import ValidationError
from .services import convert_lead_to_contact

from accounts.models import User
from businesses.models import Business
from .models import Contact, Lead

from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from accounts.models import User


class ContactTests(TestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="crmadmin",
            password="testpassword123",
            role=User.Role.ADMIN,
        )

        self.business = Business.objects.create(
            name="CRM Test Company",
            created_by=self.admin,
        )

    def test_contact_can_be_created(self):
        contact = Contact.objects.create(
            business=self.business,
            first_name="John",
            last_name="Smith",
            email="john@example.com",
            phone_number="+38344111222",
            created_by=self.admin,
        )

        self.assertEqual(contact.business, self.business)
        self.assertEqual(contact.created_by, self.admin)

    def test_business_can_have_multiple_contacts(self):
        Contact.objects.create(
            business=self.business,
            first_name="John",
            last_name="Smith",
        )

        Contact.objects.create(
            business=self.business,
            first_name="Jane",
            last_name="Smith",
        )

        self.assertEqual(self.business.contacts.count(), 2)

    def test_business_cannot_be_deleted_while_contacts_exist(self):
        from django.db.models import ProtectedError

        Contact.objects.create(
            business=self.business,
            first_name="John",
            last_name="Smith",
        )

        with self.assertRaises(ProtectedError):
            self.business.delete()

class LeadTests(TestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="leadadmin",
            password="testpassword123",
            role=User.Role.ADMIN,
        )

        self.employee = User.objects.create_user(
            username="leademployee",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
        )

    def test_lead_can_be_created(self):
        lead = Lead.objects.create(
            first_name="John",
            last_name="Doe",
            email="john@example.com",
            company_name="Example Company",
            created_by=self.admin,
            assigned_to=self.employee,
        )

        self.assertEqual(lead.created_by, self.admin)
        self.assertEqual(lead.assigned_to, self.employee)
        self.assertEqual(lead.status, Lead.Status.NEW)

    def test_lead_status_can_be_updated(self):
        lead = Lead.objects.create(
            first_name="Jane",
            last_name="Doe",
        )

        lead.status = Lead.Status.CONTACTED
        lead.save()

        lead.refresh_from_db()

        self.assertEqual(lead.status, Lead.Status.CONTACTED)

    

    def test_user_can_view_assigned_leads_relationship(self):
        Lead.objects.create(
            first_name="Mark",
            last_name="Smith",
            assigned_to=self.employee,
        )

        self.assertEqual(self.employee.assigned_leads.count(), 1)


class LeadConversionTests(TestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="conversionadmin",
            password="testpassword123",
            role=User.Role.ADMIN,
        )

        self.business = Business.objects.create(
            name="Conversion Test Company",
            created_by=self.admin,
        )

        self.lead = Lead.objects.create(
            first_name="John",
            last_name="Smith",
            email="john@example.com",
            phone_number="+38344111222",
            status=Lead.Status.QUALIFIED,
            created_by=self.admin,
        )
    def test_client_cannot_convert_lead(self):
        client = User.objects.create_user(
            username="conversionclient",
            password="testpassword123",
            role=User.Role.CLIENT,
        )

        with self.assertRaises(ValidationError):
            convert_lead_to_contact(
                lead_id=self.lead.id,
                business=self.business,
                user=client,
            )

        self.assertEqual(Contact.objects.count(), 0)

    def test_inactive_employee_cannot_convert_lead(self):
        employee = User.objects.create_user(
            username="inactiveemployee",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
            is_active=False,
        )

        with self.assertRaises(ValidationError):
            convert_lead_to_contact(
                lead_id=self.lead.id,
                business=self.business,
                user=employee,
            )

        self.assertEqual(Contact.objects.count(), 0)

    def test_unapproved_employee_cannot_convert_lead(self):
        employee = User.objects.create_user(
            username="pendingemployee",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
            approval_status=User.ApprovalStatus.PENDING,
        )

        with self.assertRaises(ValidationError):
            convert_lead_to_contact(
                lead_id=self.lead.id,
                business=self.business,
                user=employee,
            )

        self.assertEqual(Contact.objects.count(), 0)

    def test_qualified_lead_can_be_converted(self):
        contact = convert_lead_to_contact(
            lead_id=self.lead.id,
            business=self.business,
            user=self.admin,
        )

        self.lead.refresh_from_db()

        self.assertEqual(self.lead.status, Lead.Status.CONVERTED)
        self.assertEqual(self.lead.converted_contact, contact)
        self.assertEqual(contact.business, self.business)
        self.assertEqual(contact.first_name, "John")
        self.assertEqual(contact.email, "john@example.com")

    def test_unqualified_lead_cannot_be_converted(self):
        self.lead.status = Lead.Status.NEW
        self.lead.save()

        with self.assertRaises(ValidationError):
            convert_lead_to_contact(
                lead_id=self.lead.id,
                business=self.business,
                user=self.admin,
            )

        self.assertEqual(Contact.objects.count(), 0)

    def test_lead_cannot_be_converted_twice(self):
        convert_lead_to_contact(
            lead_id=self.lead.id,
            business=self.business,
            user=self.admin,
        )

        with self.assertRaises(ValidationError):
            convert_lead_to_contact(
                lead_id=self.lead.id,
                business=self.business,
                user=self.admin,
            )

        self.assertEqual(Contact.objects.count(), 1)


class LeadAPITests(APITestCase):

    def setUp(self):
        self.employee = User.objects.create_user(
            username="api_employee",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        self.client.force_authenticate(user=self.employee)

        self.lead = Lead.objects.create(
            first_name="Arber",
            last_name="Krasniqi",
            company_name="Test Company",
            status=Lead.Status.NEW,
            created_by=self.employee,
        )

    def test_employee_can_list_leads(self):
        response = self.client.get(reverse("lead-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_employee_cannot_change_created_by(self):
        another_employee = User.objects.create_user(
            username="another_employee",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        response = self.client.patch(
            reverse("lead-detail", args=[self.lead.id]),
            {
                "created_by": another_employee.id,
                "first_name": "Updated",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.lead.refresh_from_db()

        self.assertEqual(self.lead.created_by, self.employee)
        self.assertEqual(self.lead.first_name, "Updated")

    def test_employee_cannot_delete_lead(self):
        response = self.client.delete(
            reverse("lead-detail", args=[self.lead.id])
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.assertTrue(
            Lead.objects.filter(id=self.lead.id).exists()
        )


    def test_admin_can_delete_lead(self):
        admin = User.objects.create_user(
            username="api_admin",
            password="testpassword123",
            role=User.Role.ADMIN,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        self.client.force_authenticate(user=admin)

        response = self.client.delete(
            reverse("lead-detail", args=[self.lead.id])
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT,
        )

        self.assertFalse(
            Lead.objects.filter(id=self.lead.id).exists()
        )

    def test_employee_can_create_lead(self):
        data = {
            "first_name": "Besnik",
            "last_name": "Hoxha",
            "email": "besnik@example.com",
            "company_name": "New Company",
        }

        response = self.client.post(
            reverse("lead-list"),
            data,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Lead.objects.count(), 2)

        new_lead = Lead.objects.get(first_name="Besnik")
        self.assertEqual(new_lead.created_by, self.employee)

    def test_employee_can_update_lead(self):
        response = self.client.patch(
            reverse("lead-detail", args=[self.lead.id]),
            {"status": Lead.Status.CONTACTED},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.lead.refresh_from_db()
        self.assertEqual(self.lead.status, Lead.Status.CONTACTED)

    def test_client_cannot_access_leads(self):
        client_user = User.objects.create_user(
            username="api_client",
            password="testpassword123",
            role=User.Role.CLIENT,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        self.client.force_authenticate(user=client_user)

        response = self.client.get(reverse("lead-list"))

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)