from rest_framework.routers import SimpleRouter

from django.urls import include
from django.urls import path

from favorites.api import viewsets

router = SimpleRouter()
router.register('', viewsets.FavoriteViewSet, basename='favorite')

urlpatterns = [
    path('', include(router.urls)),
]
