from django.urls import include, path
from rest_framework.routers import SimpleRouter

from orders.api import viewsets

router = SimpleRouter()
router.register("", viewsets.OrderUserViewSet, "user_orders")
router.register(
    "(?P<order_id>[^/.]+)/reviews", viewsets.ReviewOrderUserViewSet, "user_order_reviews"
)

urlpatterns = [
    path("", include(router.urls)),
]
