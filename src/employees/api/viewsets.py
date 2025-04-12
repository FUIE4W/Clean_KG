from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter

from employees.api import serializers
from app.api.viewsets import DefaultModelViewSet
from employees.api.filters import EmployeeFilter
from employees.api.permissions import IsOwnerCompanyEmployee
from employees.models import EmployeeModel


class EmployeeViewSet(DefaultModelViewSet):
    queryset = EmployeeModel.objects.all()
    serializer_class = serializers.EmployeeListSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ["inn", "phone"]
    filterset_class = EmployeeFilter
    serializer_action_classes = {
        "list": serializers.EmployeeListSerializer,
        "retrieve": serializers.EmployeeListSerializer,
        "create": serializers.EmployeeCreateSerializer,
        "update": serializers.EmployeeListSerializer,
        "partial_update": serializers.EmployeeListSerializer,
    }

    def get_queryset(self):
        return EmployeeModel.objects.filter(company__owner=self.request.user)

    def perform_create(self, serializer):
        company = self.request.user.companies.last()
        return serializer.save(company_id=company.id)

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            self.permission_classes = [IsOwnerCompanyEmployee]
        return super().get_permissions()

