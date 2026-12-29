from datetime import date

from django.test import TestCase
from django.core.exceptions import ValidationError
from django.urls import reverse

from rest_framework.test import APITestCase
from rest_framework import status

from accounts.models import User
from businesses.models import Business
from .models import Project

class ProjectModelTests(TestCase):

    def setUp(self):
        self.employee = User.objects.create_user(
            username="project_employee",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        self.client_user = User.objects.create_user(
            username="project_client",
            password="testpassword123",
            role=User.Role.CLIENT,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        self.business = Business.objects.create(
            name="Project Test Business",
            created_by=self.employee,
        )

    def test_project_can_be_created(self):
        project = Project.objects.create(
            name="Website Development",
            business=self.business,
            created_by=self.employee,
        )

        self.assertEqual(project.status, Project.Status.PLANNED)

    def test_project_cannot_have_deadline_before_start_date(self):
        project = Project(
            name="Invalid Project",
            business=self.business,
            start_date=date(2027, 2, 1),
            due_date=date(2027, 1, 1),
            created_by=self.employee,
        )

        with self.assertRaises(ValidationError):
            project.full_clean()

    
class ProjectAPITests(APITestCase):

    def setUp(self):
        self.employee = User.objects.create_user(
            username="project_api_employee",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        self.admin = User.objects.create_user(
            username="project_api_admin",
            password="testpassword123",
            role=User.Role.ADMIN,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        self.client_user = User.objects.create_user(
            username="project_api_client",
            password="testpassword123",
            role=User.Role.CLIENT,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        self.business = Business.objects.create(
            name="API Project Business",
            created_by=self.employee,
        )

        self.project = Project.objects.create(
            name="Website Development",
            business=self.business,
            created_by=self.employee,
        )

        self.projects_url = reverse("project-list")

    def test_employee_can_list_projects(self):
        self.client.force_authenticate(user=self.employee)

        response = self.client.get(self.projects_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_employee_can_create_project(self):
        self.client.force_authenticate(user=self.employee)

        data = {
            "name": "Mobile Application",
            "description": "Develop a mobile application.",
            "business": self.business.id,
            "status": "PLANNED",
            "priority": "HIGH",
        }

        response = self.client.post(
            self.projects_url,
            data,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        project = Project.objects.get(name="Mobile Application")
        self.assertEqual(project.created_by, self.employee)

    def test_client_cannot_access_projects(self):
        self.client.force_authenticate(user=self.client_user)

        response = self.client.get(self.projects_url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_employee_cannot_delete_project(self):
        self.client.force_authenticate(user=self.employee)

        response = self.client.delete(
            reverse("project-detail", kwargs={"pk": self.project.id})
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_delete_project(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.delete(
            reverse("project-detail", kwargs={"pk": self.project.id})
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_employee_cannot_assign_project_to_client(self):
        self.client.force_authenticate(user=self.employee)

        data = {
            "name": "Invalid Project",
            "business": self.business.id,
            "assigned_to": self.client_user.id,
        }

        response = self.client.post(
            self.projects_url,
            data,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_employee_cannot_change_created_by(self):
        another_employee = User.objects.create_user(
            username="another_project_employee",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        self.client.force_authenticate(user=self.employee)

        data = {
            "name": "Protected Project",
            "business": self.business.id,
            "created_by": another_employee.id,
        }

        response = self.client.post(
            self.projects_url,
            data,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        project = Project.objects.get(name="Protected Project")
        self.assertEqual(project.created_by, self.employee)


    def test_project_cannot_be_assigned_to_client(self):
        project = Project(
            name="Invalid Assignment",
            business=self.business,
            assigned_to=self.client_user,
            created_by=self.employee,
        )

        with self.assertRaises(ValidationError):
            project.full_clean()

    def test_project_cannot_be_assigned_to_inactive_employee(self):
        inactive_employee = User.objects.create_user(
            username="inactive_project_employee",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
            approval_status=User.ApprovalStatus.APPROVED,
            is_active=False,
        )

        project = Project(
            name="Inactive Assignment",
            business=self.business,
            assigned_to=inactive_employee,
            created_by=self.employee,
        )

        with self.assertRaises(ValidationError):
            project.full_clean()

    def test_project_cannot_be_assigned_to_unapproved_employee(self):
        pending_employee = User.objects.create_user(
            username="pending_project_employee",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
            approval_status=User.ApprovalStatus.PENDING,
        )

        project = Project(
            name="Pending Assignment",
            business=self.business,
            assigned_to=pending_employee,
            created_by=self.employee,
        )

        with self.assertRaises(ValidationError):
            project.full_clean()
