from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.decorators.vary import vary_on_headers
from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet

from directories.api import serializers
from directories.api.filters import ServiceFilter
from directories.models import CityModel, CategoryModel, ServiceModel


class CityViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = CityModel.objects.all()
    serializer_class = serializers.CitySerializer

    @method_decorator(cache_page(60 * 1))
    @method_decorator(
        vary_on_headers(
            "Authorization",
        )
    )
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)


class CategoryViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = CategoryModel.objects.filter(parent=None)
    serializer_class = serializers.CategorySerializer

    @method_decorator(cache_page(60 * 1))
    @method_decorator(
        vary_on_headers(
            "Authorization",
        )
    )
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)


class ServiceViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = ServiceModel.objects.all()
    serializer_class = serializers.ServiceSerializer
    filterset_class = ServiceFilter

    @method_decorator(cache_page(60 * 1))
    @method_decorator(
        vary_on_headers(
            "Authorization",
        )
    )
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)
