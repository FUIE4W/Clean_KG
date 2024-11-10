from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet

from companies.api import serializers
from app.api.viewsets import ResponseWithRetrieveSerializerMixin
from companies.models import CompanyModel, FaqModel, SocialNetworkModel, GalleryModel, CompanyServiceModel


class CompanyViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    ResponseWithRetrieveSerializerMixin,
    GenericViewSet):
    queryset = CompanyModel.objects.all()
    serializer_class = serializers.CompanySerializer


class FaqViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = FaqModel.objects.all()
    serializer_class = serializers.FaqSerializer

    def get_queryset(self):
        return FaqModel.objects.filter(company_id=self.kwargs['company_id'])


class SocialNetworkViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = SocialNetworkModel.objects.all()
    serializer_class = serializers.SocialNetworkSerializer

    def get_queryset(self):
        return SocialNetworkModel.objects.filter(company_id=self.kwargs['company_id'])


class GalleryViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = GalleryModel.objects.all()
    serializer_class = serializers.GallerySerializer

    def get_queryset(self):
        return GalleryModel.objects.filter(company_id=self.kwargs['company_id'])


class CompanyServiceViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = CompanyServiceModel.objects.all()
    serializer_class = serializers.CompanyServiceSerializer

    def get_queryset(self):
        return CompanyServiceModel.objects.filter(company_id=self.kwargs['company_id'])
