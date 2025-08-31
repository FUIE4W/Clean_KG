from django.urls import include, path
from rest_framework.routers import SimpleRouter

from reviews.api import viewsets

router = SimpleRouter()

urlpatterns = [
    path("", include(router.urls)),
]
