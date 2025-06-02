from django.urls import include, path
from rest_framework.routers import SimpleRouter

from chain_of_agreement.api import viewsets

router = SimpleRouter()

urlpatterns = [
    path("", include(router.urls)),
]
