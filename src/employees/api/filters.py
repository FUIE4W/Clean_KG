from django_filters import rest_framework as filters

from employees.models import EmployeeModel


class EmployeeFilter(filters.FilterSet):

    class Meta:
        model = EmployeeModel
        fields = ["is_active", "is_blacklist", "role"]
