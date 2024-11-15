from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet

from pages.api import serializers
from pages.models import MainPageModel


class MainPageViewSet(
    mixins.ListModelMixin,
    GenericViewSet
):
    queryset = MainPageModel.objects.all()
    serializer_class = serializers.MainPageSerializer
