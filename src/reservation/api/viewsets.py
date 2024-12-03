from rest_framework import mixins
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import GenericViewSet

from reservation.api import serializers
from app.api.viewsets import DefaultCreateModelMixin, ResponseWithRetrieveSerializerMixin
from reservation.models import ReservationModel


class ReservationViewSet(
    DefaultCreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    ResponseWithRetrieveSerializerMixin,  # Response with retrieve or default serializer
    GenericViewSet, ):
    queryset = ReservationModel.objects.all()
    serializer_class = serializers.ReservationSerializer
    serializer_action_classes = {
        "create": serializers.ReservationCreateSerializer,
    }
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ReservationModel.objects.filter(user_id=self.request.user.id)

    def perform_create(self, serializer):
        return serializer.save(user_id=self.request.user.id)
