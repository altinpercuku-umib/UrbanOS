
from rest_framework.viewsets import ModelViewSet

from .models import GrantCall, GrantApplication
from .serializers import GrantCallSerializer, GrantApplicationSerializer
from crm.permissions import CanManageLeads


class GrantCallViewSet(ModelViewSet):
    serializer_class = GrantCallSerializer
    permission_classes = [CanManageLeads]

    queryset = GrantCall.objects.select_related(
        "created_by"
    ).all()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class GrantApplicationViewSet(ModelViewSet):
    serializer_class = GrantApplicationSerializer
    permission_classes = [CanManageLeads]

    queryset = GrantApplication.objects.select_related(
        "grant_call",
        "business",
        "assigned_to",
        "created_by",
    ).all()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
