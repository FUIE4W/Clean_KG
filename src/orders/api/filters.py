from django_filters import rest_framework as filters

from orders.models import OrderModel


class UserOrderFilter(filters.FilterSet):
    class Meta:
        model = OrderModel
        fields = ["status"]
