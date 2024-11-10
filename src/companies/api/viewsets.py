from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet

from companies.api import serializers
from app.api.viewsets import ResponseWithRetrieveSerializerMixin
from companies.models import CompanyModel


class CompanyViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    ResponseWithRetrieveSerializerMixin,
    GenericViewSet):
    queryset = CompanyModel.objects.all()
    serializer_class = serializers.CompanySerializer
