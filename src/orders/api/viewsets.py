from rest_framework import mixins
from rest_framework.mixins import CreateModelMixin, UpdateModelMixin
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import GenericViewSet

from app.api.viewsets import ResponseWithRetrieveSerializerMixin
from orders.api import serializers
from orders.api.filters import UserOrderFilter
from orders.api.permissions import IsReviewOrderUserPermission
from orders.models import OrderModel
from reviews.models import ReviewModel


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
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            OrderModel.objects.select_related("reservation", "foreman")
            .prefetch_related("performers")
            .filter(reservation__user_id=self.request.user.id)
        )


class ReviewOrderUserViewSet(
    CreateModelMixin,  # Create response is overriden
    UpdateModelMixin,  # Update response is overriden
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    serializer_class = serializers.ReviewOrderUserSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ReviewModel.objects.select_related("user", "order").filter(
            order_id=self.kwargs.get("order_id")
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user, order_id=self.kwargs.get("order_id"))

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({"order_id": self.kwargs.get("order_id")})
        return context

    def get_permissions(self):
        if self.action in (
            "create",
            "update",
            "partial_update",
            "destroy",
        ):
            self.permission_classes = [IsReviewOrderUserPermission]
        return super().get_permissions()
