
from datetime import date
from decimal import Decimal

from django.test import TestCase
from django.core.exceptions import ValidationError

from accounts.models import User
from businesses.models import Business
from .models import GrantCall, GrantApplication

from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse


class GrantModelTests(TestCase):

    def setUp(self):
        self.employee = User.objects.create_user(
            username="grant_employee",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        self.client_user = User.objects.create_user(
            username="grant_client",
            password="testpassword123",
            role=User.Role.CLIENT,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        self.business = Business.objects.create(
            name="Grant Test Business",
            created_by=self.employee,
        )

        self.grant = GrantCall.objects.create(
            title="Digital Transformation Grant",
            description="Funding for digital projects.",
            funding_min=Decimal("1000.00"),
            funding_max=Decimal("10000.00"),
            open_date=date(2026, 1, 1),
            deadline=date(2027, 1, 1),
            created_by=self.employee,
        )

    def test_grant_call_can_be_created(self):
        self.assertEqual(self.grant.status, GrantCall.Status.OPEN)

    def test_deadline_cannot_be_before_open_date(self):
        grant = GrantCall(
            title="Invalid Grant",
            description="Test",
            open_date=date(2027, 1, 1),
            deadline=date(2026, 1, 1),
            created_by=self.employee,
        )

        with self.assertRaises(ValidationError):
            grant.full_clean()

    def test_minimum_funding_cannot_exceed_maximum(self):
        grant = GrantCall(
            title="Invalid Funding",
            description="Test",
            funding_min=Decimal("10000.00"),
            funding_max=Decimal("5000.00"),
            open_date=date(2026, 1, 1),
            deadline=date(2027, 1, 1),
            created_by=self.employee,
        )

        with self.assertRaises(ValidationError):
            grant.full_clean()

    def test_business_can_apply_for_grant(self):
        application = GrantApplication.objects.create(
            grant_call=self.grant,
            business=self.business,
            created_by=self.employee,
        )

        self.assertEqual(application.status, GrantApplication.Status.DRAFT)

    def test_business_cannot_apply_twice_for_same_grant(self):
        GrantApplication.objects.create(
            grant_call=self.grant,
            business=self.business,
            created_by=self.employee,
        )

        duplicate = GrantApplication(
            grant_call=self.grant,
            business=self.business,
            created_by=self.employee,
        )

        with self.assertRaises(ValidationError):
            duplicate.full_clean()

    def test_application_cannot_be_assigned_to_client(self):
        application = GrantApplication(
            grant_call=self.grant,
            business=self.business,
            assigned_to=self.client_user,
            created_by=self.employee,
        )

        with self.assertRaises(ValidationError):
            application.full_clean()


class GrantAPITests(APITestCase):

    def setUp(self):
        self.employee = User.objects.create_user(
            username="grant_api_employee",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        self.admin = User.objects.create_user(
            username="grant_api_admin",
            password="testpassword123",
            role=User.Role.ADMIN,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        self.client_user = User.objects.create_user(
            username="grant_api_client",
            password="testpassword123",
            role=User.Role.CLIENT,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        self.business = Business.objects.create(
            name="API Grant Business",
            created_by=self.employee,
        )

        self.grant = GrantCall.objects.create(
            title="API Grant",
            description="Test grant",
            open_date=date(2026, 1, 1),
            deadline=date(2027, 1, 1),
            created_by=self.employee,
        )

        self.grants_url = reverse("grant-list")
        self.applications_url = reverse("grant-application-list")

    def test_employee_can_list_grants(self):
        self.client.force_authenticate(user=self.employee)

        response = self.client.get(self.grants_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_employee_can_create_grant(self):
        self.client.force_authenticate(user=self.employee)

        data = {
            "title": "New Digital Grant",
            "description": "Funding for digital development.",
            "open_date": "2026-01-01",
            "deadline": "2027-01-01",
            "status": "OPEN",
        }

        response = self.client.post(
            self.grants_url, data, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        grant = GrantCall.objects.get(title="New Digital Grant")
        self.assertEqual(grant.created_by, self.employee)

    def test_employee_can_create_grant_application(self):
        self.client.force_authenticate(user=self.employee)

        data = {
            "grant_call": self.grant.id,
            "business": self.business.id,
            "requested_amount": "5000.00",
            "notes": "Initial application.",
        }

        response = self.client.post(
            self.applications_url, data, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        application = GrantApplication.objects.get(
            grant_call=self.grant,
            business=self.business,
        )
        self.assertEqual(application.created_by, self.employee)

    def test_client_cannot_access_grants(self):
        self.client.force_authenticate(user=self.client_user)

        response = self.client.get(self.grants_url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_employee_cannot_delete_grant(self):
        self.client.force_authenticate(user=self.employee)

        response = self.client.delete(
            reverse("grant-detail", kwargs={"pk": self.grant.id})
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_delete_grant(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.delete(
            reverse("grant-detail", kwargs={"pk": self.grant.id})
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_business_cannot_apply_twice_through_api(self):
        GrantApplication.objects.create(
            grant_call=self.grant,
            business=self.business,
            created_by=self.employee,
        )

        self.client.force_authenticate(user=self.employee)

        data = {
            "grant_call": self.grant.id,
            "business": self.business.id,
        }

        response = self.client.post(
            self.applications_url, data, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(GrantApplication.objects.count(), 1)


    def test_application_can_be_assigned_to_approved_employee(self):
        application = GrantApplication(
            grant_call=self.grant,
            business=self.business,
            assigned_to=self.employee,
            created_by=self.employee,
        )

        application.full_clean()
