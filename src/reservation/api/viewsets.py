from django.utils import timezone
from rest_framework import mixins, status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from app.api.viewsets import (
    DefaultCreateModelMixin,
    DefaultUpdateModelMixin,
    ResponseWithRetrieveSerializerMixin,
)
from directories.models import TypeOfAppealModel
from reservation.api import serializers
from reservation.api.permissions import IsReservationPermission, IsReservationServicePermission
from reservation.choices import ReservationStateChoices, ReservationStatusChoices
from reservation.models import ReservationModel, ReservationServiceModel
from reservation.service import LoginReservationService, ReservationServiceLogService
from reservation.utils import get_diff


class ReservationViewSet(
    DefaultCreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    ResponseWithRetrieveSerializerMixin,  # Response with retrieve or default serializer
    GenericViewSet,
):
    queryset = ReservationModel.objects.all()
    serializer_class = serializers.ReservationSerializer
    serializer_action_classes = {
        "create": serializers.ReservationCreateSerializer,
        "state_service": serializers.ReservationStageServiceSerializer,
        "route_movement": serializers.ReservationRouteMovementSerializer,
        "state_address": serializers.ReservationStageAddressSerializer,
        "state_additionally": serializers.ReservationStageAdditionallySerializer,
        "state_changes": serializers.ReservationStateChange,
        "retrieve": serializers.ReservationRetrieveSerializer,
    }
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ReservationModel.objects.filter(user_id=self.request.user.id)

    def perform_create(self, serializer):
        type_of_appeal = TypeOfAppealModel.objects.filter(by_default=True).first()
        if not type_of_appeal:
            type_of_appeal = None
        return serializer.save(user_id=self.request.user.id, type_of_appeal=type_of_appeal)

    @action(methods=["PATCH"], detail=True, url_path="state-service")
    def state_service(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.state != ReservationStateChoices.SERVICE:
            instance.state = ReservationStateChoices.SERVICE
            instance.save(update_fields=["state"])
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated = LoginReservationService.perform_update(instance, serializer, user=request.user)
        return self.response(updated, status.HTTP_200_OK)

    @action(methods=["PATCH"], detail=True, url_path="route-movement")
    def route_movement(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.status == ReservationStatusChoices.DRAFT:
            if instance.state == ReservationStateChoices.SERVICE:
                instance.state = ReservationStateChoices.ADDRESS
            elif instance.state == ReservationStateChoices.ADDRESS:
                instance.state = ReservationStateChoices.ADDITIONALLY
            elif instance.state == ReservationStateChoices.ADDITIONALLY:
                instance.additionally_send()
            instance.save()
            return Response(data={"state": instance.state}, status=status.HTTP_200_OK)
        return Response(data={"status": instance.status}, status=status.HTTP_200_OK)

    @action(methods=["PATCH"], detail=True, url_path="state-address")
    def state_address(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.state not in [ReservationStateChoices.ADDRESS, ReservationStateChoices.SERVICE,ReservationStateChoices.CONTACT,]:
            raise ValidationError("Invalid state")
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated = LoginReservationService.perform_update(instance, serializer, user=request.user)
        return self.response(updated, status.HTTP_200_OK)

    @action(methods=["PATCH"], detail=True, url_path="state-additionally")
    def state_additionally(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.state not in [
            ReservationStateChoices.ADDITIONALLY,
            ReservationStateChoices.ADDRESS,
            ReservationStateChoices.SERVICE,
            ReservationStateChoices.CONTACT,
        ]:
            raise ValidationError("Invalid state")
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated = LoginReservationService.perform_update(instance, serializer, user=request.user)
        return self.response(updated, status.HTTP_200_OK)

    @action(methods=["PATCH"], detail=True, url_path="state-changes")
    def state_changes(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated = LoginReservationService.perform_update(instance, serializer, user=request.user)
        return self.response(updated, status.HTTP_200_OK)


class ReservationServiceViewSet(
    DefaultCreateModelMixin,
    ResponseWithRetrieveSerializerMixin,
    DefaultUpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = ReservationServiceModel.objects.all()
    serializer_class = serializers.ReservationServiceSerializer
    serializer_action_classes = {
        "update": serializers.ReservationServiceUpdateSerializer,
        "partial_update": serializers.ReservationServiceUpdateSerializer,
    }
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ReservationServiceModel.objects.filter(
            reservation_id=self.kwargs.get("reservation_id")
        )

    def perform_create(self, serializer):
        return serializer.save(reservation_id=self.kwargs.get("reservation_id"))

    def perform_update(self, serializer):
        instance = self.get_object()
        return ReservationServiceLogService.perform_update(instance, serializer, user=self.request.user)

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            self.permission_classes = [IsReservationServicePermission]
        return super().get_permissions()
