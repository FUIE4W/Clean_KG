from django.db.models.aggregates import Max, Min
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.decorators.vary import vary_on_headers
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.viewsets import GenericViewSet
from taggit.models import Tag

from directories.api import serializers
from directories.api.filters import ServiceFilter
from directories.models import (
    CategoryModel,
    CityModel,
    ItemOfExpenditureModel,
    KeyModel,
    OrderTypeModel,
    ServiceModel,
    ServicesAdditionalDetailsModel,
    TypeOfAppealModel,
    TypeOfRoomModel,
)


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
    filter_backends = [DjangoFilterBackend, OrderingFilter, SearchFilter]
    search_fields = ["name_ru", "name_ky", "name_en"]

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
    filter_backends = [DjangoFilterBackend, OrderingFilter, SearchFilter]
    search_fields = ["name_ru", "name_ky", "name_en"]
    filterset_class = ServiceFilter

    @method_decorator(cache_page(60 * 1))
    @method_decorator(
        vary_on_headers(
            "Authorization",
        )
    )
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)


class ServiceAllViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = ServiceModel.objects.all()
    serializer_class = serializers.ServiceAllSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter, SearchFilter]
    search_fields = ["name_ru", "name_ky", "name_en"]
    filterset_class = ServiceFilter

    @method_decorator(cache_page(60 * 1))
    @method_decorator(
        vary_on_headers(
            "Authorization",
        )
    )
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return (
            ServiceModel.objects.select_related("category")
            .filter(company_services__isnull=False)
            .annotate(
                min_price=Min("company_services__price"), max_price=Max("company_services__price")
            )
        )


class TagViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = Tag.objects.all()
    serializer_class = serializers.TagSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ["name"]

    @method_decorator(cache_page(60 * 1))
    @method_decorator(
        vary_on_headers(
            "Authorization",
        )
    )
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)


class TranslateVieSet(mixins.ListModelMixin, GenericViewSet):
    queryset = KeyModel.objects.all().prefetch_related("key_values")
    serializer_class = serializers.TranslateSerializer

    @method_decorator(cache_page(60 * 1))
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)


class TypeOfRoomViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = TypeOfRoomModel.objects.all()
    serializer_class = serializers.TypeOfRoomSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter, SearchFilter]
    search_fields = ["name_ru", "name_ky", "name_en"]

    @method_decorator(cache_page(60 * 1))
    @method_decorator(
        vary_on_headers(
            "Authorization",
        )
    )
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)


class ServicesAdditionalDetailsListView(mixins.ListModelMixin, GenericViewSet):
    queryset = ServicesAdditionalDetailsModel.objects.prefetch_related("selections").all()
    filter_backends = [DjangoFilterBackend, OrderingFilter, SearchFilter]
    serializer_class = serializers.ServicesAdditionalDetailsSerializer
    search_fields = ["name_ru", "name_ky", "name_en"]

    @method_decorator(cache_page(60 * 1))
    @method_decorator(
        vary_on_headers(
            "Authorization",
        )
    )
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)


class CategoriesAllViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = CategoryModel.objects.all()
    serializer_class = serializers.CategoriesAllSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter, SearchFilter]
    search_fields = ["name_ru", "name_ky", "name_en"]

    @method_decorator(cache_page(60 * 1))
    @method_decorator(
        vary_on_headers(
            "Authorization",
        )
    )
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)


class TypeOfAppealViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = TypeOfAppealModel.objects.all()
    serializer_class = serializers.TypeOfAppealSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter, SearchFilter]
    search_fields = ["name_ru", "name_ky", "name_en"]

    @method_decorator(cache_page(60 * 1))
    @method_decorator(
        vary_on_headers(
            "Authorization",
        )
    )
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)


class OrderTypeViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = OrderTypeModel.objects.all()
    serializer_class = serializers.OrderTypeSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter, SearchFilter]
    search_fields = ["name_ru", "name_ky", "name_en"]

    @method_decorator(cache_page(60 * 1))
    @method_decorator(
        vary_on_headers(
            "Authorization",
        )
    )
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)


class ItemOfExpenditureViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = ItemOfExpenditureModel.objects.filter(parent=None)
    serializer_class = serializers.ItemOfExpenditureSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter, SearchFilter]
    search_fields = ["name_ru", "name_ky", "name_en"]

    @method_decorator(cache_page(60 * 1))
    @method_decorator(
        vary_on_headers(
            "Authorization",
        )
    )
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)
