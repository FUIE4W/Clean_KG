from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status, mixins
from rest_framework.exceptions import ValidationError
from rest_framework.filters import SearchFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from memos.api import serializers
from app.api.viewsets import DefaultModelViewSet
from memos.api.filters import MemosFilter
from memos.api.permissions import IsOwnerMemosPermission, IsOwnerMemoFilePermission
from memos.choices import MemosStatusChoices
from memos.models import MemosModel, MemoFileModel


class MemosViewSet(DefaultModelViewSet):
    queryset = MemosModel.objects.all()
    permission_classes = [IsAuthenticated]
    serializer_action_classes = {
        "create": serializers.MemosCreateSerializer,
        "list": serializers.MemosListSerializer,
        "retrieve": serializers.MemosDetailSerializer,
        "update": serializers.MemosUpdateSerializer,
        "partial_update": serializers.MemosUpdateSerializer,
    }
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ["initiator__first_name", "initiator__last_name", "initiator__patronymic"]
    filterset_class = MemosFilter

    def get_queryset(self):
        return MemosModel.objects.filter(company_id=self.kwargs['company_id']).select_related(
            "chain_of_agreement",
            "counter_party",
            "item_of_expenditure",
            "order"
        ).prefetch_related("files")

    def perform_create(self, serializer):
        return serializer.save(company_id=self.kwargs['company_id'], initiator=self.request.user.employees.first())

    def perform_update(self, serializer):
        instance = self.get_object()
        if instance.status != MemosStatusChoices.CREATED:
            raise ValidationError(f"Редактировать можно только со статусом {MemosStatusChoices.CREATED}.")
        return serializer.save()

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "list", "retrieve"):
            self.permission_classes = [IsOwnerMemosPermission]
        return super().get_permissions()


class MemoFileViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin, GenericViewSet):
    queryset = MemoFileModel.objects.all()
    permission_classes = [IsAuthenticated]
    serializer_class = serializers.MemoUploadMultipleFilesSerializer

    def get_queryset(self):
        return MemoFileModel.objects.filter(memo_id=self.kwargs['memo_id'], memo__status=MemosStatusChoices.CREATED)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.context["memo_id"] = self.kwargs["memo_id"]
        serializer.is_valid(raise_exception=True)
        files = serializer.save()
        return Response(serializers.MemoFileSerializer(files, many=True).data, status=status.HTTP_201_CREATED)

    def get_permissions(self):
        if self.action in ("create", "destroy"):
            self.permission_classes = [IsOwnerMemoFilePermission]
        return super().get_permissions()
