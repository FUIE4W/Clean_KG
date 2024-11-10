from rest_framework.routers import SimpleRouter

from django.urls import include
from django.urls import path

from companies.api import viewsets

router = SimpleRouter()
router.register("companies", viewsets.CompanyViewSet, "companies")

urlpatterns = [
    path('', include(router.urls)),
]
