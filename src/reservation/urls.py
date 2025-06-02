from django.urls import include, path
from rest_framework.routers import SimpleRouter

from reservation.api import viewsets

app_name = "reservation"

router = SimpleRouter()
router.register("", viewsets.ReservationViewSet, "reservation")
router.register(
    "(?P<reservation_id>[^/.]+)/reservation-services",
    viewsets.ReservationServiceViewSet,
    "reservation_services",
)

urlpatterns = [
    path("", include(router.urls)),
]
