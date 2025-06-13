from django_filters import rest_framework as filters

from chain_of_agreement.models import ChainOfAgreementModel
from companies.models import CompanyModel, CompanyServiceModel, CounterPartyModel
from directories.models import CategoryModel
from orders.models import OrderModel
from reservation.models import ReservationModel


class CompanyFilter(filters.FilterSet):
    category_id = filters.CharFilter(method="filter_by_category_id")

    class Meta:
        model = CompanyModel
        fields = ["category_id", "services__service_id", "city"]

    def filter_by_category_id(self, queryset, name, value):
        lookup = "__".join(["services__service__category_id", "in"])
        if value:
            categories = CategoryModel.objects.filter(pk=value)
            categories_ids = []
            for category in categories:
                for id in category.get_descendants(include_self=True):
                    categories_ids.append(id)
            return queryset.filter(**{lookup: categories_ids}).distinct()
        else:
            return queryset.filter(**{})


class CompanyServiceFilter(filters.FilterSet):
    category_id = filters.CharFilter(method="filter_by_category_id")
    typeof_rooms = filters.CharFilter(field_name="service__typeof_rooms", lookup_expr="exact")

    class Meta:
        model = CompanyServiceModel
        fields = ["category_id", "typeof_rooms"]

    def filter_by_category_id(self, queryset, name, value):
        lookup = "__".join(["service__category_id", "in"])
        if value:
            categories = CategoryModel.objects.filter(pk=value)
            categories_ids = []
            for category in categories:
                for id in category.get_descendants(include_self=True):
                    categories_ids.append(id)
            return queryset.filter(**{lookup: categories_ids}).distinct()
        else:
            return queryset.filter(**{})


class CompanyCategoryFilter(filters.FilterSet):
    class Meta:
        model = CategoryModel
        fields = ["typeof_rooms"]


class CounterPartyFilter(filters.FilterSet):
    class Meta:
        model = CounterPartyModel
        fields = ["type_counterparty"]


class CompanyReservationFilter(filters.FilterSet):
    class Meta:
        model = ReservationModel
        fields = ["status"]


class CompanyOrderModelFilter(filters.FilterSet):
    class Meta:
        model = OrderModel
        fields = ["status"]


class CompanyChainOfAgreementFilter(filters.FilterSet):
    class Meta:
        model = ChainOfAgreementModel
        fields = ["initiator"]
