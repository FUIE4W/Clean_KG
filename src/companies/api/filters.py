from django_filters import rest_framework as filters

from companies.models import CompanyModel


class CompanyFilter(filters.FilterSet):

    class Meta:
        model = CompanyModel
        fields = ['services__service_id']
