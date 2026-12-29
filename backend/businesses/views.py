
from rest_framework.viewsets import ModelViewSet

from .models import Business
from .serializers import BusinessSerializer
from crm.permissions import CanManageLeads


class BusinessViewSet(ModelViewSet):
    serializer_class = BusinessSerializer
    permission_classes = [CanManageLeads]

    queryset = Business.objects.select_related(
        "created_by"
    ).all().order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
