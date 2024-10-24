from django.urls import include, path
from rest_framework.routers import SimpleRouter

from directories.api import viewsets

app_name = "directories"

router = SimpleRouter()
router.register("cities", viewsets.CityViewSet, "cities")

urlpatterns = [
    path("", include(router.urls)),
]
