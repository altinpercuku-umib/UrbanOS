from django.test import TestCase
from django.core.exceptions import ValidationError
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from accounts.models import User
from businesses.models import Business
from crm.models import Contact, Lead
from .models import Activity


class ActivityModelTests(TestCase):

    def setUp(self):
        self.employee = User.objects.create_user(
            username="activity_employee",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        self.business = Business.objects.create(
            name="Test Business",
            created_by=self.employee,
        )

        self.other_business = Business.objects.create(
            name="Other Business",
            created_by=self.employee,
        )

        self.contact = Contact.objects.create(
            business=self.business,
            first_name="Arber",
            last_name="Krasniqi",
            created_by=self.employee,
        )

        self.lead = Lead.objects.create(
            first_name="Besnik",
            last_name="Hoxha",
            created_by=self.employee,
        )

    def test_activity_can_be_linked_to_business(self):
        activity = Activity(
            title="Business follow-up",
            business=self.business,
            created_by=self.employee,
        )

        activity.full_clean()

    def test_activity_can_be_linked_to_lead(self):
        activity = Activity(
            title="Lead phone call",
            lead=self.lead,
            created_by=self.employee,
        )

        activity.full_clean()

    def test_activity_cannot_be_assigned_to_unapproved_employee(self):
        unapproved_employee = User.objects.create_user(
            username="unapproved_employee",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
            approval_status=User.ApprovalStatus.PENDING,
        )

        activity = Activity(
            title="Test task",
            business=self.business,
            assigned_to=unapproved_employee,
            created_by=self.employee,
        )

        with self.assertRaises(ValidationError):
            activity.full_clean()

    def test_activity_cannot_be_assigned_to_unapproved_employee(self):
        unapproved_employee = User.objects.create_user(
            username="unapproved_employee",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
            approval_status=User.ApprovalStatus.PENDING,
        )

        activity = Activity(
            title="Test task",
            business=self.business,
            assigned_to=unapproved_employee,
            created_by=self.employee,
        )

        with self.assertRaises(ValidationError):
            activity.full_clean()

    def test_activity_cannot_be_assigned_to_client(self):
        client_user = User.objects.create_user(
            username="activity_client",
            password="testpassword123",
            role=User.Role.CLIENT,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        activity = Activity(
            title="Test task",
            business=self.business,
            assigned_to=client_user,
            created_by=self.employee,
        )

        with self.assertRaises(ValidationError):
            activity.full_clean()

    def test_activity_cannot_be_assigned_to_inactive_employee(self):
        inactive_employee = User.objects.create_user(
            username="inactive_employee",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
            approval_status=User.ApprovalStatus.APPROVED,
            is_active=False,
        )

        activity = Activity(
            title="Test task",
            business=self.business,
            assigned_to=inactive_employee,
            created_by=self.employee,
        )

        with self.assertRaises(ValidationError):
            activity.full_clean()

    def test_activity_requires_related_record(self):
        activity = Activity(
            title="Unlinked activity",
            created_by=self.employee,
        )

        with self.assertRaises(ValidationError):
            activity.full_clean()

    def test_contact_must_belong_to_selected_business(self):
        activity = Activity(
            title="Invalid contact activity",
            business=self.other_business,
            contact=self.contact,
            created_by=self.employee,
        )

        with self.assertRaises(ValidationError):
            activity.full_clean()

    def test_contact_and_lead_must_be_related(self):
        activity = Activity(
            title="Invalid lead contact activity",
            contact=self.contact,
            lead=self.lead,
            created_by=self.employee,
        )

        with self.assertRaises(ValidationError):
            activity.full_clean()


class ActivityAPITests(APITestCase):

    def setUp(self):
        self.employee = User.objects.create_user(
            username="api_employee",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        self.client_user = User.objects.create_user(
            username="api_client",
            password="testpassword123",
            role=User.Role.CLIENT,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        self.business = Business.objects.create(
            name="API Test Business",
            created_by=self.employee,
        )

        self.list_url = reverse("activity-list")

    def test_employee_cannot_assign_activity_to_client(self):
        self.client.force_authenticate(user=self.employee)

        data = {
            "title": "Invalid assignment",
            "activity_type": "TASK",
            "business": self.business.id,
            "assigned_to": self.client_user.id,
        }

        response = self.client.post(self.list_url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Activity.objects.count(), 0)
    def test_employee_cannot_assign_activity_to_client(self):
        self.client.force_authenticate(user=self.employee)

        data = {
            "title": "Invalid assignment",
            "activity_type": "TASK",
            "business": self.business.id,
            "assigned_to": self.client_user.id,
        }

        response = self.client.post(self.list_url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Activity.objects.count(), 0)


    def test_employee_cannot_change_created_by(self):
        another_employee = User.objects.create_user(
            username="another_employee",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        self.client.force_authenticate(user=self.employee)

        data = {
            "title": "Protected creator test",
            "activity_type": "TASK",
            "business": self.business.id,
            "created_by": another_employee.id,
        }

        response = self.client.post(self.list_url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        activity = Activity.objects.get(title="Protected creator test")

        self.assertEqual(activity.created_by, self.employee)
        self.assertNotEqual(activity.created_by, another_employee)


    def test_admin_can_delete_activity(self):
        admin_user = User.objects.create_user(
            username="api_admin",
            password="testpassword123",
            role=User.Role.ADMIN,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        activity = Activity.objects.create(
            title="Activity to delete",
            business=self.business,
            created_by=self.employee,
        )

        self.client.force_authenticate(user=admin_user)

        response = self.client.delete(
            reverse("activity-detail", kwargs={"pk": activity.id})
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Activity.objects.filter(pk=activity.id).exists())

    def test_employee_can_list_activities(self):
        self.client.force_authenticate(user=self.employee)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_employee_can_create_activity(self):
        self.client.force_authenticate(user=self.employee)

        data = {
            "title": "Follow up with client",
            "activity_type": "CALL",
            "description": "Discuss project requirements.",
            "status": "PENDING",
            "business": self.business.id,
        }

        response = self.client.post(self.list_url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Activity.objects.count(), 1)
        self.assertEqual(Activity.objects.first().created_by, self.employee)

    def test_client_cannot_access_activities(self):
        self.client.force_authenticate(user=self.client_user)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_employee_cannot_delete_activity(self):
        activity = Activity.objects.create(
            title="Test activity",
            business=self.business,
            created_by=self.employee,
        )

        self.client.force_authenticate(user=self.employee)

        response = self.client.delete(
            reverse("activity-detail", kwargs={"pk": activity.id})
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)