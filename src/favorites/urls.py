from django.urls import include, path
from rest_framework.routers import SimpleRouter

from favorites.api import viewsets

router = SimpleRouter()
router.register("", viewsets.FavoriteViewSet, basename="favorite")

urlpatterns = [
    path("", include(router.urls)),
]
