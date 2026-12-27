from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated

from .models import Lead
from .serializers import LeadSerializer
from .permissions import IsApprovedStaff


class LeadViewSet(ModelViewSet):
    serializer_class = LeadSerializer
    permission_classes = [IsAuthenticated, IsApprovedStaff]

    queryset = Lead.objects.select_related(
        "assigned_to",
        "created_by",
        "converted_contact",
    ).all()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)