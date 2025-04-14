from django.db import IntegrityError
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _

from employees.models import EmployeeModel
from users.models import User
from users.tasks import send_phone_activation_code_task


class EmployeeListSerializer(serializers.ModelSerializer):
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


class EmployeeCreateSerializer(serializers.ModelSerializer):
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
        )

    def create(self, validated_data):
        try:
            user = User.objects.get(phone=validated_data["phone"], is_active=False)
        except User.DoesNotExist:
            user = User.objects.create_user(
                phone=validated_data["phone"],
                first_name=validated_data["first_name"],
                last_name=validated_data["last_name"],
                patronymic=validated_data.get("patronymic"),
                inn=validated_data["inn"]
            )
        try:
            instance = EmployeeModel.objects.create(user=user, **validated_data)
            send_phone_activation_code_task.delay(user.id)
        except IntegrityError:
            raise serializers.ValidationError(
                _("Сотрудник с такими значениями полей Пользователь и Компания уже существует."))
        return instance

