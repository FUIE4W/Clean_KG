from rest_framework import mixins
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import GenericViewSet
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter

from employees.api import serializers
from app.api.viewsets import ResponseWithRetrieveSerializerMixin
from employees.api.filters import EmployeeFilter
from employees.models import EmployeeModel


class EmployeeViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    ResponseWithRetrieveSerializerMixin,
    GenericViewSet):
    queryset = EmployeeModel.objects.all()
    serializer_class = serializers.EmployeeSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ["iin", "phone"]
    filterset_class = EmployeeFilter

    def get_queryset(self):
        return EmployeeModel.objects.filter(company__owner=self.request.user)
