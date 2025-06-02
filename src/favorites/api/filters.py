from django_filters import rest_framework as filters

from favorites.choices import FavoriteChoices
from favorites.models import FavoriteModel


class FavoriteFilter(filters.FilterSet):
    type = filters.ChoiceFilter(method="filter_by_type", choices=FavoriteChoices.choices)

    class Meta:
        model = FavoriteModel
        fields = ["type"]

    def filter_by_type(self, queryset, name, value):
        if value == "company":
            return queryset.filter(company__isnull=False)
        elif value == "employee":
            return queryset.filter(employee__isnull=False)
        return queryset
