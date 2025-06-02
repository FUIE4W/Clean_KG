from django.urls import include, path
from rest_framework.routers import SimpleRouter

from pages.api import viewsets

router = SimpleRouter()
router.register("main", viewsets.MainPageViewSet, "main_page")

urlpatterns = [
    path("", include(router.urls)),
]
