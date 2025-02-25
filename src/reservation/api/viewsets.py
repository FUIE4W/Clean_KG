from rest_framework import mixins, status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from directories.models import TypeOfAppealModel
from reservation.api import serializers
from app.api.viewsets import DefaultCreateModelMixin, ResponseWithRetrieveSerializerMixin, DefaultUpdateModelMixin
from reservation.api.permissions import IsReservationServicePermission, IsReservationPermission
from reservation.choices import ReservationStateChoices, ReservationStatusChoices
from reservation.models import ReservationModel, ReservationServiceModel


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
        "state_service": serializers.ReservationStageServiceSerializer,
        "route_movement": serializers.ReservationRouteMovementSerializer,
        "state_contact": serializers.ReservationStageContactSerializer,
        "state_address": serializers.ReservationStageAddressSerializer,
        "state_payment": serializers.ReservationStagePaymentSerializer,
        "state_additionally": serializers.ReservationStageAdditionallySerializer,
        "state_changes": serializers.ReservationStateChange,
    }
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ReservationModel.objects.filter(user_id=self.request.user.id)

    def perform_create(self, serializer):
        type_of_appeal = TypeOfAppealModel.objects.filter(by_default=True).first()
        if not type_of_appeal:
            type_of_appeal = None
        return serializer.save(user_id=self.request.user.id, type_of_appeal=type_of_appeal)

    def get_permissions(self):
        if self.action in ("state_service", "route_movement", "state_contact", "state_address", "state_payment"):
            self.permission_classes = [IsReservationPermission]
        return super().get_permissions()

    @action(methods=["PATCH"], detail=True, url_path="state-service")
    def state_service(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.state != ReservationStateChoices.SERVICE:
            raise ValidationError("Invalid state")
        serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return self.response(instance, status.HTTP_200_OK)

    @action(methods=["PATCH"], detail=True, url_path="route-movement")
    def route_movement(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.status == ReservationStatusChoices.DRAFT:
            if instance.state == ReservationStateChoices.SERVICE:
                instance.state = ReservationStateChoices.CONTACT
            elif instance.state == ReservationStateChoices.CONTACT:
                instance.state = ReservationStateChoices.ADDRESS
            elif instance.state == ReservationStateChoices.ADDRESS:
                instance.state = ReservationStateChoices.PAYMENT
            elif instance.state == ReservationStateChoices.PAYMENT:
                instance.state = ReservationStateChoices.ADDITIONALLY
            elif instance.state == ReservationStateChoices.ADDITIONALLY:
                instance.additionally_send()
            instance.save()
            return Response(data={"state": instance.state}, status=status.HTTP_200_OK)
        return Response(data={"status": instance.status}, status=status.HTTP_200_OK)

    @action(methods=["PATCH"], detail=True, url_path="state-contact")
    def state_contact(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.state != ReservationStateChoices.CONTACT:
            raise ValidationError("Invalid state")
        serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return self.response(instance, status.HTTP_200_OK)

    @action(methods=["PATCH"], detail=True, url_path="state-address")
    def state_address(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.state != ReservationStateChoices.ADDRESS:
            raise ValidationError("Invalid state")
        serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return self.response(instance, status.HTTP_200_OK)

    @action(methods=["PATCH"], detail=True, url_path="state-payment")
    def state_payment(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.state != ReservationStateChoices.PAYMENT:
            raise ValidationError("Invalid state")
        serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return self.response(instance, status.HTTP_200_OK)

    @action(methods=["PATCH"], detail=True, url_path="state-additionally")
    def state_additionally(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.state != ReservationStateChoices.ADDITIONALLY:
            raise ValidationError("Invalid state")
        serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return self.response(instance, status.HTTP_200_OK)

    @action(methods=["PATCH"], detail=True, url_path="state-changes")
    def state_changes(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return self.response(instance, status.HTTP_200_OK)


class ReservationServiceViewSet(
    DefaultCreateModelMixin,
    ResponseWithRetrieveSerializerMixin,
    DefaultUpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet):
    queryset = ReservationServiceModel.objects.all()
    serializer_class = serializers.ReservationServiceSerializer
    serializer_action_classes = {
        "update": serializers.ReservationServiceUpdateSerializer,
        "partial_update": serializers.ReservationServiceUpdateSerializer,
    }
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ReservationServiceModel.objects.filter(reservation_id=self.kwargs.get("reservation_id"))

    def perform_create(self, serializer):
        return serializer.save(reservation_id=self.kwargs.get("reservation_id"))

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            self.permission_classes = [IsReservationServicePermission]
        return super().get_permissions()
