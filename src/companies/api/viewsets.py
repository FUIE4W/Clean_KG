from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models import Avg, Case, Count, IntegerField, Q, Value, When
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins, status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.mixins import CreateModelMixin, UpdateModelMixin
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from app.api.viewsets import (
    DefaultCreateModelMixin,
    DefaultModelViewSet,
    DefaultUpdateModelMixin,
    ResponseWithRetrieveSerializerMixin,
)
from chain_of_agreement.models import ChainOfAgreementModel, ChainOfAgreementStageModel
from companies.api import serializers
from companies.api.filters import (
    CompanyCategoryFilter,
    CompanyChainOfAgreementFilter,
    CompanyFilter,
    CompanyOrderModelFilter,
    CompanyReservationFilter,
    CompanyServiceFilter,
    CounterPartyFilter,
)
from companies.api.permissions import (
    IsCompanyReservationAddressPermission,
    IsCompanyReservationServicePermission,
    IsCounterPartyPermission,
    IsOwner,
    IsOwnerChainOfAgreementStagePermission,
    IsOwnerCompany,
    IsOwnerCompanyChainOfAgreementPermission,
    IsOwnerCompanyNumbers,
    IsOwnerCompanyOrderPermission,
)
from companies.models import (
    CompanyModel,
    CompanyNumbersModel,
    CompanyServiceModel,
    CounterPartyModel,
    FaqModel,
    GalleryModel,
    SocialNetworkModel,
    WorkingHoursModel,
)
from directories.models import CategoryModel
from employees.models import EmployeeModel
from orders.choices import OrderStatusChoices
from orders.models import OrderModel
from reservation.choices import ReservationStatusChoices
from reservation.models import ReservationModel, ReservationServiceModel
from users.models import AddressModel, ContactPersonModel


class CompanyViewSet(
    mixins.RetrieveModelMixin,
    DefaultUpdateModelMixin,  # Update response is overriden
    mixins.ListModelMixin,
    ResponseWithRetrieveSerializerMixin,  # Response with retrieve or default serializer
    GenericViewSet,
):
    queryset = CompanyModel.objects.all()
    serializer_class = serializers.CompanySerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ["name"]
    ordering_fields = ["avg_rating", "reviews_count", "certified_company"]
    filterset_class = CompanyFilter
    lookup_field = "slug"

    serializer_action_classes = {
        "update": serializers.CompanyUpdateSerializer,
        "partial_update": serializers.CompanyUpdateSerializer,
        "list": serializers.CompanySerializer,
        "retrieve": serializers.CompanySerializer,
    }

    def get_permissions(self):
        if self.action in ("update", "partial_update"):
            self.permission_classes = [IsOwner]
        return super().get_permissions()

    def get_queryset(self):
        """
        Returns a queryset of companies with optimized statistics annotations.

        Annotations:
        - avg_rating: Average rating from order reviews
        - reviews_count: Total number of unique reviews
        - orders_count: Total number of unique orders
        """
        return (
            CompanyModel.objects.select_related("city", "settings")  # Optimize related field access
            .prefetch_related("equipment")  # Optimize M2M field access
            .annotate(
                avg_rating=Avg(
                    "reservations__orders__review__rating",
                    filter=Q(reservations__orders__review__isnull=False),
                ),
                reviews_count=Count(
                    "reservations__orders__review",
                    distinct=True,
                    filter=Q(reservations__orders__review__isnull=False),
                ),
                orders_count=Count(
                    "reservations__orders",
                    distinct=True,
                    filter=Q(reservations__orders__isnull=False),
                ),
            )
        )


class FaqViewSet(DefaultModelViewSet):
    queryset = FaqModel.objects.all()
    serializer_class = serializers.FaqSerializer

    def get_queryset(self):
        return FaqModel.objects.filter(company_id=self.kwargs["company_id"])

    def perform_create(self, serializer):
        try:
            return serializer.save(company_id=self.kwargs["company_id"])
        except DjangoValidationError as e:
            raise DRFValidationError(e.message_dict if hasattr(e, "message_dict") else e.messages)

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            self.permission_classes = [IsOwnerCompany]
        return super().get_permissions()


class SocialNetworkViewSet(DefaultModelViewSet):
    queryset = SocialNetworkModel.objects.all()
    serializer_class = serializers.SocialNetworkSerializer

    def get_queryset(self):
        return SocialNetworkModel.objects.filter(company_id=self.kwargs["company_id"])

    def perform_create(self, serializer):
        return serializer.save(company_id=self.kwargs["company_id"])

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            self.permission_classes = [IsOwnerCompany]
        return super().get_permissions()


class GalleryViewSet(DefaultModelViewSet):
    queryset = GalleryModel.objects.all()
    serializer_class = serializers.GallerySerializer

    def get_queryset(self):
        return GalleryModel.objects.filter(company_id=self.kwargs["company_id"])

    def perform_create(self, serializer):
        return serializer.save(company_id=self.kwargs["company_id"])

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            self.permission_classes = [IsOwnerCompany]
        return super().get_permissions()


class CompanyServiceViewSet(DefaultModelViewSet):
    queryset = CompanyServiceModel.objects.all()
    serializer_class = serializers.CompanyListServiceSerializer
    serializer_action_classes = {
        "create": serializers.CompanyCreateServiceSerializer,
        "update": serializers.CompanyUpdateServiceSerializer,
        "partial_update": serializers.CompanyUpdateServiceSerializer,
        "list": serializers.CompanyListServiceSerializer,
        "retrieve": serializers.CompanyListServiceSerializer,
    }
    filterset_class = CompanyServiceFilter

    def get_queryset(self):
        return CompanyServiceModel.objects.filter(company_id=self.kwargs["company_id"])

    def perform_create(self, serializer):
        return serializer.save(company_id=self.kwargs["company_id"])

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            self.permission_classes = [IsOwnerCompany]
        return super().get_permissions()


class WorkingHoursViewSet(DefaultModelViewSet):
    queryset = WorkingHoursModel.objects.all()
    serializer_class = serializers.WorkingHoursSerializer
    serializer_action_classes = {
        "list": serializers.WorkingHoursSerializer,
        "retrieve": serializers.WorkingHoursSerializer,
        "create": serializers.WorkingHoursCreateSerializer,
        "update": serializers.WorkingHoursUpdateSerializer,
        "partial_update": serializers.WorkingHoursUpdateSerializer,
    }

    def get_queryset(self):
        """
        Returns a queryset of WorkingHoursModel filtered by company_id and ordered by days of the week.

        The days of the week are ordered from Monday (1) to Sunday (7).
        """
        days_order = Case(
            When(day="monday", then=Value(1)),
            When(day="tuesday", then=Value(2)),
            When(day="wednesday", then=Value(3)),
            When(day="thursday", then=Value(4)),
            When(day="friday", then=Value(5)),
            When(day="saturday", then=Value(6)),
            When(day="sunday", then=Value(7)),
            output_field=IntegerField(),
        )
        return WorkingHoursModel.objects.filter(company_id=self.kwargs["company_id"]).order_by(
            days_order
        )

    def perform_create(self, serializer):
        return serializer.save(company_id=self.kwargs["company_id"])

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            self.permission_classes = [IsOwnerCompany]
        return super().get_permissions()


class EmployeeViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = EmployeeModel.objects.all()
    serializer_class = serializers.EmployeeSerializer

    def get_queryset(self):
        return EmployeeModel.objects.filter(company_id=self.kwargs["company_id"], is_top=True)


class CounterPartyViewSet(DefaultModelViewSet):
    queryset = CounterPartyModel.objects.all()
    serializer_class = serializers.CounterPartySerializer
    serializer_action_classes = {
        "create": serializers.CounterPartyCreateSerializer,
        "update": serializers.CounterPartyUpdateSerializer,
        "partial_update": serializers.CounterPartyUpdateSerializer,
        "list": serializers.CounterPartySerializer,
        "retrieve": serializers.CounterPartySerializer,
    }
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ["first_name", "last_name", "patronymic"]
    filterset_class = CounterPartyFilter

    def get_queryset(self):
        return CounterPartyModel.objects.filter(company_id=self.kwargs["company_id"])

    def perform_create(self, serializer):
        return serializer.save(company_id=self.kwargs["company_id"])

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            self.permission_classes = [IsOwnerCompany]
        if self.action in ("list", "retrieve"):
            self.permission_classes = [IsCounterPartyPermission]
        return super().get_permissions()


class CompanyCategoryViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = CategoryModel.objects.all()
    serializer_class = serializers.CompanyCategorySerializer
    filterset_class = CompanyCategoryFilter

    def get_queryset(self):
        return (
            CategoryModel.objects.filter(
                Q(services__company_services__company_id=self.kwargs["company_id"])
                | Q(children__services__company_services__company_id=self.kwargs["company_id"])
            )
            .filter(parent__isnull=True)
            .distinct()
        )


class CompanyNumbersViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    ResponseWithRetrieveSerializerMixin,
    GenericViewSet,
):
    queryset = CompanyNumbersModel.objects.all()
    serializer_class = serializers.CompanyNumbersSerializer

    def perform_create(self, serializer):
        return serializer.save(company_id=self.kwargs["company_id"])

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            self.permission_classes = [IsOwnerCompanyNumbers]
        return super().get_permissions()


class CompanyCompetitorsViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = CompanyModel.objects.all()
    serializer_class = serializers.CompanySerializer

    def get_queryset(self):
        company_id = self.kwargs["company_id"]
        return (
            CompanyModel.objects.filter(
                services__service_id__in=CompanyServiceModel.objects.filter(
                    company_id=company_id, company__certified_company=False
                ).values_list("service_id", flat=True)
            )
            .exclude(id=company_id)
            .distinct()
        )


class CompanyReservationViewSet(
    DefaultCreateModelMixin,
    mixins.RetrieveModelMixin,
    DefaultUpdateModelMixin,  # Update response is overriden
    mixins.ListModelMixin,
    ResponseWithRetrieveSerializerMixin,  # Response with retrieve or default serializer
    GenericViewSet,
):
    queryset = ReservationModel.objects.all()
    serializer_class = serializers.CompanyReservationRetrieveSerializer
    permission_classes = [IsAuthenticated]
    filterset_class = CompanyReservationFilter

    serializer_action_classes = {
        "create": serializers.CompanyReservationCreateSerializer,
        "list": serializers.CompanyReservationListSerializer,
        "retrieve": serializers.CompanyReservationRetrieveSerializer,
        "update": serializers.CompanyReservationUpdateSerializer,
        "partial_update": serializers.CompanyReservationUpdateSerializer,
        "route_movement": serializers.CompanyReservationRouteMovementSerializer,
        "closed_unsuccessfully": serializers.CompanyReservationClosedUnsuccessfullySerializer,
        "change_manager": serializers.CompanyReservationManagerSerializer,
    }

    def get_queryset(self):
        return ReservationModel.objects.filter(company_id=self.kwargs["company_id"]).exclude(
            status=ReservationStatusChoices.DRAFT
        )

    def perform_create(self, serializer):
        return serializer.save(
            company_id=self.kwargs["company_id"],
            manager=self.request.user.employees.first(),
            status=ReservationStatusChoices.NEW_APPEAL,
        )

    def get_permissions(self):
        if self.action in (
                "create",
                "update",
                "partial_update",
                "route_movement",
                "closed_unsuccessfully",
                "change_manager",
        ):
            self.permission_classes = [IsOwnerCompany]
        return super().get_permissions()

    @action(methods=["PATCH"], detail=True, url_path="route-movement")
    def route_movement(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.status == ReservationStatusChoices.NEW_APPEAL:
            instance.manager = self.request.user.employees.first()
            instance.status = ReservationStatusChoices.IN_PROCESSING
        elif instance.status == ReservationStatusChoices.IN_PROCESSING:
            instance.status = ReservationStatusChoices.TRANSFERRED_TO_ORDER
            instance.transferred_to_order()
        instance.save()
        return Response(data={"status": instance.status}, status=status.HTTP_200_OK)

    @action(methods=["PATCH"], detail=True, url_path="closed-unsuccessfully")
    def closed_unsuccessfully(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(data={"status": instance.status}, status=status.HTTP_200_OK)

    @action(methods=["PATCH"], detail=True, url_path="change-manager")
    def change_manager(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class CompanyReservationServiceViewSet(
    DefaultCreateModelMixin,
    ResponseWithRetrieveSerializerMixin,
    DefaultUpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = ReservationServiceModel.objects.all()
    serializer_class = serializers.CompanyReservationServiceSerializer
    serializer_action_classes = {
        "update": serializers.CompanyReservationServiceUpdateSerializer,
        "partial_update": serializers.CompanyReservationServiceUpdateSerializer,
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
            self.permission_classes = [IsCompanyReservationServicePermission]
        return super().get_permissions()


class CompanyReservationAddressViewSet(
    DefaultCreateModelMixin,
    UpdateModelMixin,
    ResponseWithRetrieveSerializerMixin,
    GenericViewSet,
):
    queryset = AddressModel.objects.all()
    serializer_class = serializers.CompanyReservationAddressUpdateSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ("update", "partial_update"):
            self.permission_classes = [IsCompanyReservationAddressPermission]
        return super().get_permissions()

    def perform_create(self, serializer):
        user = ReservationModel.objects.get(id=self.kwargs.get("reservation_id"))
        if user.user:
            return serializer.save(user_id=user.user.id)
        else:
            raise ValidationError(
                detail="There is no user in this booking",
            )


class CompanyReservationContactPersonViewSet(
    DefaultCreateModelMixin,
    UpdateModelMixin,
    ResponseWithRetrieveSerializerMixin,
    GenericViewSet,
):
    queryset = ContactPersonModel.objects.all()
    serializer_class = serializers.CompanyReservationContactPersonUpdateSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ("update", "partial_update"):
            self.permission_classes = [IsCompanyReservationAddressPermission]
        return super().get_permissions()

    def perform_create(self, serializer):
        return serializer.save(address_id=self.kwargs.get("address_id"))


class CompanyOrderViewSet(
    mixins.RetrieveModelMixin,
    DefaultUpdateModelMixin,  # Update response is overriden
    mixins.ListModelMixin,
    ResponseWithRetrieveSerializerMixin,  # Response with retrieve or default serializer
    GenericViewSet,
):
    queryset = OrderModel.objects.all()
    serializer_action_classes = {
        "list": serializers.CompanyOrderListSerializer,
        "retrieve": serializers.CompanyOrderRetrieveSerializer,
        "update": serializers.CompanyOrderUpdateSerializer,
        "partial_update": serializers.CompanyOrderUpdateSerializer,
        "route_movement": serializers.CompanyOrderRouteMovementSerializer,
        "closed_unsuccessfully": serializers.CompanyOrderClosedUnsuccessfullySerializer,
    }
    filterset_class = CompanyOrderModelFilter

    def get_queryset(self):
        return (
            OrderModel.objects.select_related("reservation", "foreman", "review")
            .prefetch_related("performers")
            .filter(reservation__company_id=self.kwargs["company_id"])
        )

    @action(methods=["PATCH"], detail=True, url_path="route-movement")
    def route_movement(self, request, *args, **kwargs):
        instance = self.get_object()
        transitions = {
            OrderStatusChoices.IN_PROCESSING: OrderStatusChoices.TRANSFERRED_BRIGADE,
            OrderStatusChoices.TRANSFERRED_BRIGADE: OrderStatusChoices.EXECUTION,
            OrderStatusChoices.EXECUTION: OrderStatusChoices.COMPLETED,
            OrderStatusChoices.COMPLETED: OrderStatusChoices.SUCCESSFULLY_COMPLETED,
        }

        current = instance.status
        if current == OrderStatusChoices.IN_PROCESSING:
            # Avoid loading all performers; use an existence check.
            if (not instance.performers.exists()) and instance.foreman is None:
                raise ValidationError(
                    "A foreman and at least one performer are required to proceed with the order."
                )

        next_status = transitions.get(current)
        if next_status:
            instance.status = next_status
            instance.save(update_fields=["status"])
        else:
            # Keep current behavior (no-op) but still respond consistently.
            # No save() needed if nothing changed.
            pass

        return Response(data={"status": instance.status}, status=status.HTTP_200_OK)

    @action(methods=["PATCH"], detail=True, url_path="closed-unsuccessfully")
    def closed_unsuccessfully(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(data={"status": instance.status}, status=status.HTTP_200_OK)

    def get_permissions(self):
        if self.action in (
                "update",
                "partial_update",
                "route_movement",
                "closed_unsuccessfully",
        ):
            self.permission_classes = [IsOwnerCompanyOrderPermission]
        return super().get_permissions()


class CompanyChainOfAgreementViewSet(DefaultModelViewSet):
    queryset = ChainOfAgreementModel.objects.all()
    permission_classes = [IsAuthenticated]
    serializer_action_classes = {
        "create": serializers.ChainOfAgreementCreateSerializer,
        "update": serializers.ChainOfAgreementUpdateSerializer,
        "partial_update": serializers.ChainOfAgreementUpdateSerializer,
        "list": serializers.ChainOfAgreementListSerializer,
        "retrieve": serializers.ChainOfAgreementRetrieveSerializer,
    }
    filterset_class = CompanyChainOfAgreementFilter

    def get_queryset(self):
        return ChainOfAgreementModel.objects.filter(company_id=self.kwargs["company_id"])

    def perform_create(self, serializer):
        return serializer.save(company_id=self.kwargs["company_id"])

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "retrieve"):
            self.permission_classes = [IsOwnerCompanyChainOfAgreementPermission]
        return super().get_permissions()


class ChainOfAgreementStageViewSet(
    CreateModelMixin, UpdateModelMixin, mixins.DestroyModelMixin, GenericViewSet
):
    queryset = ChainOfAgreementStageModel.objects.all()
    serializer_class = serializers.ChainOfAgreementStageCreateUpdateSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ChainOfAgreementStageModel.objects.filter(
            chain_of_agreement_id=self.kwargs["chain_of_agreement_id"]
        )

    def perform_create(self, serializer):
        return serializer.save(chain_of_agreement_id=self.kwargs["chain_of_agreement_id"])

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            self.permission_classes = [IsOwnerChainOfAgreementStagePermission]
        return super().get_permissions()
