from rest_framework import serializers

from employees.models import EmployeeModel


class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmployeeModel
        fields = (
            "id",
            "first_name",
            "last_name",
            "patronymic",
            "inn",
            "email",
            "phone",
            "address",
            "position",
            "telegram",
            "role",
            "work_experience",
            "start_of_work",
            "avatar",
            "is_blacklist",
            "is_active"
        )
