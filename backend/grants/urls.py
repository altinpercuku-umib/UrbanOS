
from rest_framework.routers import DefaultRouter

from .views import GrantCallViewSet, GrantApplicationViewSet

router = DefaultRouter()

router.register(
    r"grants",
    GrantCallViewSet,
    basename="grant",
)

router.register(
    r"grant-applications",
    GrantApplicationViewSet,
    basename="grant-application",
)

urlpatterns = router.urls
