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

    def perform_update(self, serializer):
        instance = self.get_object()
        log_fields = [
            "state",
            "status",
            "date_time_of_cleaning",
            "regularity",
            "contact_person_id",
            "address_id",
            "payment_method",
            "additional_information",
            "first_name",
            "last_name",
            "patronymic",
            "email",
            "phones",
        ]

        def serialize_value(value):
            if value is None:
                return None
            elif hasattr(value, 'isoformat'):  # datetime objects
                return value.isoformat()
            elif hasattr(value, 'all'):  # QuerySet or Manager
                return list(value.all().values())
            elif hasattr(value, '__dict__') and hasattr(value, 'id'):  # Model instances
                return value.id
            else:
                return value

        old_data = {f: serialize_value(getattr(instance, f)) for f in log_fields}
        updated = serializer.save()
        new_data = {f: serialize_value(getattr(updated, f)) for f in log_fields}

        diff = {}
        for f in log_fields:
            if old_data[f] != new_data[f]:
                diff[f] = {
                    "old": old_data[f],
                    "new": new_data[f],
                }

        if diff:
            entry = {"timestamp": timezone.now().isoformat(), **diff}
            history = updated.changes if updated.changes else []
            history.append(entry)
            updated.changes = history
            updated.save(update_fields=["changes"])

        return updated

    @action(methods=["PATCH"], detail=True, url_path="state-service")
    def state_service(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.state != ReservationStateChoices.SERVICE:
            raise ValidationError("Invalid state")
        serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return self.response(instance, status.HTTP_200_OK)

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
        if instance.state != ReservationStateChoices.ADDRESS:
            raise ValidationError("Invalid state")
        serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return self.response(instance, status.HTTP_200_OK)

    @action(methods=["PATCH"], detail=True, url_path="state-additionally")
    def state_additionally(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.state != ReservationStateChoices.ADDITIONALLY:
            raise ValidationError("Invalid state")
        serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return self.response(instance, status.HTTP_200_OK)

    @action(methods=["PATCH"], detail=True, url_path="state-changes")
    def state_changes(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated = self.perform_update(serializer)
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

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            self.permission_classes = [IsReservationServicePermission]
        return super().get_permissions()
