from django_filters import rest_framework as filters

from directories.models import CategoryModel, ServiceModel


class ServiceFilter(filters.FilterSet):
    category = filters.CharFilter(method="filter_by_category")

    class Meta:
        model = ServiceModel
        fields = ["category"]

    def filter_by_category(self, queryset, name, value):
        lookup = "__".join(["category_id", "in"])
        if value:
            categories = CategoryModel.objects.filter(pk=value)
            categories_ids = []
            for category in categories:
                for id in category.get_descendants(include_self=True):
                    categories_ids.append(id)
            return queryset.filter(**{lookup: categories_ids}).distinct()
        else:
            return queryset.filter(**{})
