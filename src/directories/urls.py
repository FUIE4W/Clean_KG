from rest_framework.routers import SimpleRouter

from django.urls import include
from django.urls import path

from directories.api import viewsets

app_name = "directories"

router = SimpleRouter()
router.register('cities', viewsets.CityViewSet, 'cities')

urlpatterns = [
    path('', include(router.urls)),
]
