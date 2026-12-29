
from rest_framework.viewsets import ModelViewSet

from .models import Project
from .serializers import ProjectSerializer
from crm.permissions import CanManageLeads


class ProjectViewSet(ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [CanManageLeads]

    queryset = Project.objects.select_related(
        "business",
        "assigned_to",
        "created_by",
    ).all()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
