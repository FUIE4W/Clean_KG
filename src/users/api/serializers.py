from django.contrib.auth import password_validation
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from rest_framework.generics import get_object_or_404

from companies.models import CompanyModel, CompanySettingModel
from directories.api.serializers import CitySerializer
from users.models import (
    ActivationCode,
    AddressContactPersonModel,
    AddressModel,
    ContactPersonModel,
    User,
)
from users.tasks import send_phone_activation_code_task


class UserCompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyModel
        fields = ("id", "slug")


class UserSerializer(serializers.ModelSerializer):
    company = serializers.SerializerMethodField()
    company_settings = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "company",
            "company_id",
            "employee_id",
            "employee_company_id",
            "username",
            "first_name",
            "last_name",
            "email",
            "phone",
            "telegram",
            "avatar",
            "role",
            "patronymic",
            "inn",
            "date_of_birth",
            "whatsapp",
            "company_settings",
        )

    def get_company(self, obj):
        if obj.company_id:
            company = obj.companies.first()
            return UserCompanySerializer(company).data
        if obj.employee_id:
            employee = obj.employees.first()
            if employee and hasattr(employee, "company"):
                return UserCompanySerializer(employee.company).data
        return None

    def get_company_settings(self, obj):
        from companies.api.serializers import CompanySettingSerializer

        company = None

        if obj.company_id:
            company = obj.companies.first()
        elif obj.employee_id:
            employee = obj.employees.first()
            if employee and hasattr(employee, "company"):
                company = employee.company

        if company:
            try:
                settings = company.settings
            except CompanySettingModel.DoesNotExist:
                settings = CompanySettingModel.objects.create(company=company)

            return CompanySettingSerializer(settings).data

        return None


class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "first_name",
            "last_name",
            "telegram",
            "avatar",
            "patronymic",
            "inn",
            "date_of_birth",
            "whatsapp",
        )


class UserPhoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("phone", "first_name", "last_name")

    def create(self, validated_data):
        validated_data["is_active"] = False
        instance = super().create(validated_data)
        send_phone_activation_code_task.delay(instance.id)
        instance.save()
        return instance

    def validate_phone(self, value):
        # Проверяем, состоит ли код только из цифр
        if not value.isdigit():
            raise serializers.ValidationError("Телефон должен содержать только цифры.")

        # Проверяем длину
        if len(value) != 12:
            raise serializers.ValidationError("Телефон должен содержать 12 цифр.")

        # Проверяем, что первые 3 цифры — это код страны (например, 996)
        if not value.startswith("996"):
            raise serializers.ValidationError("Телефон страны должен начинаться с '996'.")

        return value


class ResetActivateSerializer(serializers.Serializer):
    phone = serializers.CharField()

    def validate_phone(self, phone):
        # Проверяем, состоит ли код только из цифр
        if not phone.isdigit():
            raise serializers.ValidationError("Телефон должен содержать только цифры.")

        # Проверяем длину
        if len(phone) != 12:
            raise serializers.ValidationError("Телефон должен содержать 12 цифр.")

        # Проверяем, что первые 3 цифры — это код страны (например, 996)
        if not phone.startswith("996"):
            raise serializers.ValidationError("Телефон страны должен начинаться с '996'.")

        phone = phone.lower()
        try:
            user = User.objects.get(phone=phone, is_active=False)
        except User.DoesNotExist:
            raise serializers.ValidationError(_("Пользователь уже активирован"))
        send_phone_activation_code_task.delay(user.id)
        return phone


class ResetPasswordSerializer(serializers.Serializer):
    phone = serializers.CharField()

    def validate_phone(self, phone):
        if not phone.isdigit():
            raise serializers.ValidationError("Телефон должен содержать только цифры.")

        if len(phone) != 12:
            raise serializers.ValidationError("Телефон должен содержать 12 цифр.")

        if not phone.startswith("996"):
            raise serializers.ValidationError("Телефон страны должен начинаться с '996'.")

        phone = phone.lower()
        try:
            user = User.objects.get(phone=phone, is_active=True)
        except User.DoesNotExist:
            raise serializers.ValidationError(_("Пользователь уже активирован"))
        send_phone_activation_code_task.delay(user.id)
        return phone


class ActivationSerializer(serializers.Serializer):
    code = serializers.CharField()

    def validate(self, attrs):
        code = attrs.get("code")
        try:
            code_obj = ActivationCode.objects.get(code=code, verified=False)
        except ActivationCode.DoesNotExist:
            raise serializers.ValidationError({"code": _("Код не существует")})

        if not ActivationCode.objects.timeout(code=code):
            raise serializers.ValidationError({"code": _("Код просрочен")})
        else:
            attrs["user"] = get_object_or_404(User, phone=code_obj.phone)
        code_obj.verified = True
        code_obj.save(update_fields=["verified"])
        return attrs

    def create(self, validated_data):
        user = validated_data.get("user")
        user.is_active = True
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    phone = serializers.CharField()

    def validate_phone(self, phone):
        # Проверяем, состоит ли код только из цифр
        if not phone.isdigit():
            raise serializers.ValidationError("Телефон должен содержать только цифры.")

        # Проверяем длину
        if len(phone) != 12:
            raise serializers.ValidationError("Телефон должен содержать 12 цифр.")

        # Проверяем, что первые 3 цифры — это код страны (например, 996)
        if not phone.startswith("996"):
            raise serializers.ValidationError("Телефон страны должен начинаться с '996'.")

        phone = phone.lower()
        try:
            user = User.objects.get(phone=phone, is_active=True)
        except User.DoesNotExist:
            raise serializers.ValidationError(_("Пользователь не найден"))
        send_phone_activation_code_task.delay(user.id)

        return phone


class AddressContactPersonSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactPersonModel
        fields = ("id", "first_name", "last_name", "middle_name", "contact_person", "phone")

    def validate_phone(self, value):
        # Проверяем, состоит ли код только из цифр
        if not value.isdigit():
            raise serializers.ValidationError("Телефон должен содержать только цифры.")

        # Проверяем длину
        if len(value) != 12:
            raise serializers.ValidationError("Телефон должен содержать 12 цифр.")

        # Проверяем, что первые 3 цифры — это код страны (например, 996)
        if not value.startswith("996"):
            raise serializers.ValidationError("Телефон страны должен начинаться с '996'.")

        return value


class AddressListSerializer(serializers.ModelSerializer):
    city = CitySerializer()
    address_contact_persons = AddressContactPersonSerializer(many=True)

    class Meta:
        model = AddressModel
        fields = (
            "id",
            "city",
            "address",
            "house_number",
            "number_of_apartments",
            "entrance_number",
            "floor",
            "intercom_code",
            "is_default",
            "additional_information",
            "address_contact_persons",
        )


class AddressSerializer(serializers.ModelSerializer):
    city = CitySerializer()
    address_contact_persons = AddressContactPersonSerializer(many=True)

    class Meta:
        model = AddressModel
        fields = (
            "id",
            "city",
            "address",
            "house_number",
            "number_of_apartments",
            "entrance_number",
            "floor",
            "intercom_code",
            "is_default",
            "additional_information",
            "address_contact_persons",
        )


class AddressCreateSerializer(serializers.ModelSerializer):
    address_contact_persons = AddressContactPersonSerializer(many=True, required=False)

    class Meta:
        model = AddressModel
        fields = (
            "id",
            "city",
            "address",
            "house_number",
            "number_of_apartments",
            "entrance_number",
            "floor",
            "intercom_code",
            "is_default",
            "additional_information",
            "address_contact_persons",
        )

    def create(self, validated_data):
        address_contact_persons = validated_data.pop("address_contact_persons", None)
        address = AddressModel.objects.create(**validated_data)
        if address_contact_persons:
            for contact_person in address_contact_persons:
                ContactPersonModel.objects.create(address=address, **contact_person)
        else:
            user = self.context["request"].user
            ContactPersonModel.objects.create(
                address=address,
                first_name=user.first_name,
                last_name=user.last_name,
                middle_name=user.patronymic,
                contact_person="Я сам",
                phone=user.phone,
            )
        return address


class AddressUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = AddressModel
        fields = (
            "id",
            "city",
            "address",
            "house_number",
            "number_of_apartments",
            "entrance_number",
            "floor",
            "intercom_code",
            "is_default",
            "additional_information",
        )


class ContactPersonSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactPersonModel
        fields = ("id", "first_name", "last_name", "middle_name", "phone", "contact_person")


class TelegramUserSerializer(serializers.Serializer):
    telegram_username = serializers.CharField()
    chat_id = serializers.CharField()

    def validate(self, attrs):
        telegram_username = attrs.get("telegram_username")
        chat_id = attrs.get("chat_id")
        try:
            user = User.objects.get(telegram=telegram_username)
        except User.DoesNotExist:
            raise serializers.ValidationError("object_does_not_exist")
        else:
            user.chat_id = chat_id
            user.save()
            attrs["user"] = user
        return attrs

    def create(self, validated_data):
        user = validated_data.get("user")
        return user


class PasswordChangeSerializer(serializers.Serializer):
    code = serializers.CharField()
    new_password1 = serializers.CharField(max_length=128, write_only=True, required=True)
    new_password2 = serializers.CharField(max_length=128, write_only=True, required=True)

    def validate(self, data):
        if data["new_password1"] != data["new_password2"]:
            raise serializers.ValidationError({"new_password2": _("Пароли не совпадают.")})
        try:
            code_obj = ActivationCode.objects.get(code=data["code"], verified=False)
        except ActivationCode.DoesNotExist:
            raise serializers.ValidationError({"code": _("Неверный или уже использованный код.")})

        if not ActivationCode.objects.timeout(code=data["code"]):
            raise serializers.ValidationError({"code": _("Код просрочен.")})

        data["user"] = get_object_or_404(User, phone=code_obj.phone)
        password_validation.validate_password(data["new_password1"], data["user"])

        code_obj.verified = True
        code_obj.save(update_fields=["verified"])
        return data

    def create(self, validated_data):
        user = validated_data.get("user")
        user.set_password(validated_data["new_password1"])
        user.is_active = True
        user.save()
        return user


class CurrentUserChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password1 = serializers.CharField(required=True)
    new_password2 = serializers.CharField(required=True)

    def validate_old_password(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Текущий пароль указан неверно.")
        return value

    def validate(self, data):
        if data["new_password1"] != data["new_password2"]:
            raise serializers.ValidationError("Новые пароли не совпадают.")
        password_validation.validate_password(data["new_password1"], self.context["request"].user)
        return data

    def save(self, **kwargs):
        user = self.context["request"].user
        user.set_password(self.validated_data["new_password1"])
        user.save()
        return user
