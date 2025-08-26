from django.urls import include, path
from rest_framework.routers import SimpleRouter

from orders.api import viewsets

router = SimpleRouter()
router.register("", viewsets.OrderUserViewSet, "user_orders")

urlpatterns = [
    path("", include(router.urls)),
]
