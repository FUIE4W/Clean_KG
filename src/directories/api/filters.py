from django_filters import rest_framework as filters

from directories.models import ServiceModel


class ServiceFilter(filters.FilterSet):

    class Meta:
        model = ServiceModel
        fields = ['category']
