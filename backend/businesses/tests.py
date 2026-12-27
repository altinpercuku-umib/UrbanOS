
from django.test import TestCase
from django.core.exceptions import ValidationError

from accounts.models import User
from .models import Business, BusinessMembership, BusinessAssignment


class BusinessMembershipTests(TestCase):

    def setUp(self):
        self.business = Business.objects.create(
            name="Test Company",
        )

    def test_approved_client_can_become_member(self):
        client = User.objects.create_user(
            username="testclient",
            password="testpassword123",
            role=User.Role.CLIENT,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        membership = BusinessMembership(
            business=self.business,
            user=client,
            role=BusinessMembership.MembershipRole.OWNER,
        )

        membership.full_clean()

    def test_employee_cannot_become_business_member(self):
        employee = User.objects.create_user(
            username="testemployee",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
        )

        membership = BusinessMembership(
            business=self.business,
            user=employee,
        )

        with self.assertRaises(ValidationError):
            membership.full_clean()

    def test_pending_client_cannot_become_business_member(self):
        client = User.objects.create_user(
            username="pendingclient",
            password="testpassword123",
            role=User.Role.CLIENT,
            approval_status=User.ApprovalStatus.PENDING,
        )

        membership = BusinessMembership(
            business=self.business,
            user=client,
        )

        with self.assertRaises(ValidationError):
            membership.full_clean()


class BusinessAssignmentTests(TestCase):

    def setUp(self):
        self.business = Business.objects.create(
            name="Assignment Test Company",
        )

        self.admin = User.objects.create_user(
            username="testadmin",
            password="testpassword123",
            role=User.Role.ADMIN,
        )

    def test_approved_employee_can_be_assigned(self):
        employee = User.objects.create_user(
            username="approvedemployee",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
            approval_status=User.ApprovalStatus.APPROVED,
        )

        assignment = BusinessAssignment(
            business=self.business,
            employee=employee,
            assigned_by=self.admin,
        )

        assignment.full_clean()

    def test_client_cannot_be_assigned_as_employee(self):
        client = User.objects.create_user(
            username="assignmentclient",
            password="testpassword123",
            role=User.Role.CLIENT,
        )

        assignment = BusinessAssignment(
            business=self.business,
            employee=client,
            assigned_by=self.admin,
        )

        with self.assertRaises(ValidationError):
            assignment.full_clean()

    def test_employee_cannot_assign_other_employees(self):
        employee = User.objects.create_user(
            username="assigner",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
        )

        another_employee = User.objects.create_user(
            username="anotheremployee",
            password="testpassword123",
            role=User.Role.EMPLOYEE,
        )

        assignment = BusinessAssignment(
            business=self.business,
            employee=another_employee,
            assigned_by=employee,
        )

        with self.assertRaises(ValidationError):
            assignment.full_clean()


class BusinessCreatorTests(TestCase):
    def test_business_records_its_creator(self):
        admin = User.objects.create_user(
            username="businesscreator",
            password="testpassword123",
            role=User.Role.ADMIN,
        )

        business = Business.objects.create(
            name="Creator Tracking Test",
            created_by=admin,
        )

        # Check that the business points to the correct user.
        self.assertEqual(business.created_by, admin)

        # Check that the reverse relationship works.
        self.assertTrue(
            admin.created_businesses.filter(id=business.id).exists()
        )