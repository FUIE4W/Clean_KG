from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins, status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.filters import SearchFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from app.api.viewsets import DefaultModelViewSet
from memos.api import serializers
from memos.api.filters import MemosFilter
from memos.api.permissions import IsOwnerMemoFilePermission, IsOwnerMemosPermission
from memos.choices import (
    MemoAgreementDecisionChoices,
    MemoAgreementStageChoices,
    MemosStatusChoices,
)
from memos.models import MemoAgreementModel, MemoFileModel, MemosModel
from memos.utils import escape_telegram_markdown
from notifications.models import NotificationModel


class MemosViewSet(DefaultModelViewSet):
    queryset = MemosModel.objects.all()
    permission_classes = [IsAuthenticated]
    serializer_action_classes = {
        "create": serializers.MemosCreateSerializer,
        "list": serializers.MemosListSerializer,
        "retrieve": serializers.MemosDetailSerializer,
        "update": serializers.MemosUpdateSerializer,
        "partial_update": serializers.MemosUpdateSerializer,
        "route_movement": serializers.MemosRouteMovementSerializer,
        "decision": serializers.DecisionSerializer,
    }
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ["initiator__first_name", "initiator__last_name", "initiator__patronymic"]
    filterset_class = MemosFilter

    def get_queryset(self):
        return (
            MemosModel.objects.filter(company_id=self.kwargs["company_id"])
            .select_related("chain_of_agreement", "counter_party", "item_of_expenditure", "order")
            .prefetch_related("files")
        )

    def perform_create(self, serializer):
        return serializer.save(
            company_id=self.kwargs["company_id"], initiator=self.request.user.employees.first()
        )

    def perform_update(self, serializer):
        instance = self.get_object()
        if instance.status != MemosStatusChoices.CREATED:
            raise ValidationError(
                f"Редактировать можно только со статусом {MemosStatusChoices.CREATED}."
            )
        return serializer.save()

    def get_permissions(self):
        if self.action in (
            "create",
            "update",
            "partial_update",
            "destroy",
            "list",
            "retrieve",
            "route_movement",
            "decision",
        ):
            self.permission_classes = [IsOwnerMemosPermission]
        return super().get_permissions()

    @action(methods=["PATCH"], detail=True, url_path="route-movement")
    def route_movement(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.status == MemosStatusChoices.CREATED:
            instance.status = MemosStatusChoices.AGREEMENT
            instance.save()
        elif instance.status == MemosStatusChoices.REJECTED:
            instance.status = MemosStatusChoices.AGREEMENT
            instance.save()
        else:
            raise ValidationError(f"Невозможно изменить статус на {instance.status}.")
        return Response(data={"status": instance.status}, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], url_path="decision/(?P<agreement_id>[^/.]+)")
    def decision(self, request, agreement_id=None, *args, **kwargs):
        instance = self.get_object()
        memo_agreement = MemoAgreementModel.objects.get(id=agreement_id, memo_id=instance.id)
        serializer = self.get_serializer(memo_agreement, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        if memo_agreement.stage == MemoAgreementStageChoices.AGREEMENT:
            if (
                instance.status == MemosStatusChoices.AGREEMENT
                and memo_agreement.decision == MemoAgreementDecisionChoices.SUBMIT_PAYMENT
            ):
                self._create_next_agreement_stage(memo_agreement)
            else:
                self._reject_memo(instance)
        if memo_agreement.stage == MemoAgreementStageChoices.PAYMENT_CONFIRMATION:
            if (
                instance.status == MemosStatusChoices.TRANSFERRED_PAYMENT
                and memo_agreement.decision == MemoAgreementDecisionChoices.CONFIRM_PAYMENT
            ):
                if instance.chain_of_agreement.closed_by:
                    instance.status = MemosStatusChoices.WAITING_DOCUMENTS
                    instance.save()
                instance.status = MemosStatusChoices.COMPLETED
                instance.save()
        if memo_agreement.stage == MemoAgreementStageChoices.WAITING_DOCUMENTS:
            if (
                instance.status == MemosStatusChoices.WAITING_DOCUMENTS
                and memo_agreement.decision == MemoAgreementDecisionChoices.GET_DOCUMENTS
            ):
                instance.status = MemosStatusChoices.COMPLETED
                instance.save()
        return Response(data={"status": instance.status}, status=status.HTTP_200_OK)

    def _create_next_agreement_stage(self, agreement: MemoAgreementModel):
        memo = agreement.memo
        current_employee = agreement.employee

        stages = memo.chain_of_agreement.chain_of_agreement_stages.order_by("order")
        current_stage = stages.filter(agreement_by=current_employee).first()

        if not current_stage:
            if memo.chain_of_agreement.familiarizer == current_employee:
                self._mark_memo_as_agreed(memo)
            return

        next_stage = stages.filter(order__gt=current_stage.order).order_by("order").first()

        if next_stage:
            MemoAgreementModel.objects.create(
                memo=memo, employee=next_stage.agreement_by, stage="agreement"
            )
            self._notify(next_stage.agreement_by.user, "СОГЛАСУЙТЕ Заявку", memo)
        else:
            self._mark_memo_as_agreed(memo)

    def _notify(self, user, title, memo):
        title = escape_telegram_markdown(title)
        number = escape_telegram_markdown(str(memo.id))
        amount = escape_telegram_markdown(str(memo.amount))
        due_date = escape_telegram_markdown(
            memo.payment_term.strftime("%d.%m.%Y") if memo.payment_term else ""
        )
        description = escape_telegram_markdown(memo.description or "")
        full_url = escape_telegram_markdown(f"https://example.com/{number}")

        content = f"""*{title}*

    *Заявка:* {number}  
    *Сумма:* {amount} сом  
    *Срок оплаты:* {due_date}"""

        if description:
            content += f"\n*Описание:* {description}"

        content += f"\n\n[Перейти к заявке]({full_url})"
        NotificationModel.objects.create(user=user, content=content)

    def _mark_memo_as_agreed(self, memo):
        memo.status = MemosStatusChoices.TRANSFERRED_PAYMENT
        memo.save()

    def _reject_memo(self, memo):
        memo.status = MemosStatusChoices.REJECTED
        memo.save()


class MemoFileViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin, GenericViewSet):
    queryset = MemoFileModel.objects.all()
    permission_classes = [IsAuthenticated]
    serializer_class = serializers.MemoUploadMultipleFilesSerializer

    def get_queryset(self):
        return MemoFileModel.objects.filter(
            memo_id=self.kwargs["memo_id"], memo__status=MemosStatusChoices.CREATED
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.context["memo_id"] = self.kwargs["memo_id"]
        serializer.is_valid(raise_exception=True)
        files = serializer.save()
        return Response(
            serializers.MemoFileSerializer(files, many=True).data, status=status.HTTP_201_CREATED
        )

    def get_permissions(self):
        if self.action in ("create", "destroy"):
            self.permission_classes = [IsOwnerMemoFilePermission]
        return super().get_permissions()
