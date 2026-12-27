from rest_framework.permissions import BasePermission
from accounts.models import User


class IsApprovedStaff(BasePermission):
    """
    Only active, approved employees and administrators can manage leads.
    """

    def has_permission(self, request, view):
        user = request.user

        return (
            user.is_authenticated
            and user.is_active
            and user.approval_status == User.ApprovalStatus.APPROVED
            and user.role in [
                User.Role.EMPLOYEE,
                User.Role.ADMIN,
                User.Role.SUPER_ADMIN,
            ]
        )