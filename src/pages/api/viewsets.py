from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet

from pages.api import serializers
from pages.models import MainPageModel, PrivacyPolicyModel, SoglasieModel


class MainPageViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = MainPageModel.objects.all()
    serializer_class = serializers.MainPageSerializer


class SoglasiePageViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = SoglasieModel.objects.all()
    serializer_class = serializers.SoglasiePageSerializer


class PrivacyPolicyPageViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = PrivacyPolicyModel.objects.all()
    serializer_class = serializers.PrivacyPolicyPageSerializer
