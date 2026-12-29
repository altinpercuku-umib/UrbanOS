from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("crm.urls")),
    path("api/activities/", include("activities.urls")),
    path("api/", include("grants.urls")),
    path("api/", include("projects.urls")),
    path("api/", include("businesses.urls")),
]