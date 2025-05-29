from django_filters import rest_framework as filters

from memos.models import MemosModel


class MemosFilter(filters.FilterSet):
    class Meta:
        model = MemosModel
        fields = ["status"]
