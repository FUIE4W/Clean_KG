from django.urls import include, path
from rest_framework.routers import SimpleRouter

from pages.api import viewsets

router = SimpleRouter()
router.register("main", viewsets.MainPageViewSet, "main_page")
router.register("soglasie", viewsets.SoglasiePageViewSet, "soglasie_page")
router.register("privacy-policy", viewsets.PrivacyPolicyPageViewSet, "privacy_policy_page")

urlpatterns = [
    path("", include(router.urls)),
]
