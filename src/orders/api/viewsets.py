from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet

from app.api.viewsets import ResponseWithRetrieveSerializerMixin
from orders.api import serializers
from orders.api.filters import UserOrderFilter
from orders.models import OrderModel


class OrderUserViewSet(
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    ResponseWithRetrieveSerializerMixin,
    GenericViewSet,
):
    filterset_class = UserOrderFilter
    serializer_action_classes = {
        "list": serializers.UserOrderListSerializer,
        "retrieve": serializers.UserOrderRetrieveSerializer,
    }

    def get_queryset(self):
        return (
            OrderModel.objects.select_related("reservation", "foreman")
            .prefetch_related("performers")
            .filter(reservation__user_id=self.request.user.id)
        )
