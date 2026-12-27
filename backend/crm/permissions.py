from rest_framework.permissions import BasePermission
from accounts.models import User


class IsApprovedStaff(BasePermission):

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


class CanManageLeads(BasePermission):

    def has_permission(self, request, view):
        user = request.user

        if not user.is_authenticated or not user.is_active:
            return False

        if user.approval_status != User.ApprovalStatus.APPROVED:
            return False

        if user.role not in [
            User.Role.EMPLOYEE,
            User.Role.ADMIN,
            User.Role.SUPER_ADMIN,
        ]:
            return False

        if request.method == "DELETE":
            return user.role in [
                User.Role.ADMIN,
                User.Role.SUPER_ADMIN,
            ]

        return True