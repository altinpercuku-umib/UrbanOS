from rest_framework.viewsets import ModelViewSet

from .models import Activity
from .serializers import ActivitySerializer
from crm.permissions import CanManageLeads


class ActivityViewSet(ModelViewSet):
    serializer_class = ActivitySerializer
    permission_classes = [CanManageLeads]

    queryset = Activity.objects.select_related(
        "assigned_to",
        "created_by",
        "business",
        "contact",
        "lead",
    ).all()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)