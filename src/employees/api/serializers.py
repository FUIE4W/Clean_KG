from django.db import IntegrityError
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from companies.models import CompanyModel
from employees.models import EmployeeModel
from users.choices import RoleChoices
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
            "is_active",
            "blacklist_reason",
            "is_top",
        )

    def validate(self, data):
        request = self.context.get("request")
        company = self.instance.company if self.instance else None
        inn = data.get("inn")

        # Если объект создаётся, нужно определить компанию (например, через request.user)
        if not company and request:
            # Предполагаем, что у пользователя одна компания
            company = CompanyModel.objects.filter(owner=request.user).first()
            if not company:
                raise serializers.ValidationError("Компания не найдена для текущего пользователя.")

        if inn and company:
            qs = EmployeeModel.objects.filter(company=company, inn=inn)
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)

            if qs.exists():
                raise serializers.ValidationError(
                    {"inn": "Сотрудник с таким ИНН уже существует в этой компании."}
                )

        return data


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
            "is_top",
        )
        extra_kwargs = {"telegram": {"required": True}}

    def create(self, validated_data):
        try:
            user = User.objects.get(phone=validated_data["phone"])
        except User.DoesNotExist:
            user = User.objects.create_user(
                phone=validated_data["phone"],
                first_name=validated_data.get("first_name", ""),
                last_name=validated_data.get("last_name", ""),
                patronymic=validated_data.get("patronymic", ""),
                inn=validated_data["inn"],
                role=RoleChoices.IS_EMPLOYEE,
            )
        try:
            instance = EmployeeModel.objects.create(user=user, **validated_data)
            send_phone_activation_code_task.delay(user.id)
        except IntegrityError:
            raise serializers.ValidationError(
                _("Сотрудник с такими значениями полей Пользователь и Компания уже существует.")
            )
        return instance
