from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from rest_framework.generics import get_object_or_404

from companies.models import CompanyModel
from directories.api.serializers import CitySerializer
from employees.models import EmployeeModel
from users.models import ActivationCode, AddressContactPersonModel, AddressModel, User, ContactPersonModel
from users.tasks import send_phone_activation_code_task


class UserSerializer(serializers.ModelSerializer):
    remote_addr = serializers.SerializerMethodField()
    is_employee = serializers.SerializerMethodField()
    is_owner_company = serializers.SerializerMethodField()
    is_executor = serializers.SerializerMethodField()
    is_owners = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "phone",
            "telegram",
            "avatar",
            "remote_addr",
            "is_employee",
            "is_owner_company",
            "is_owners",
            "is_executor",
        )

    def get_remote_addr(self, obj):
        return self.context["request"].META["REMOTE_ADDR"]

    def get_is_employee(self, obj):
        return EmployeeModel.objects.filter(user=obj).exists()

    def get_is_owner_company(self, obj):
        return CompanyModel.objects.filter(owner=obj).exists()

    def get_is_owners(self, obj):
        return CompanyModel.objects.filter(owner=obj).exists()

    def get_is_executor(self, obj):
        employee_instances = EmployeeModel.objects.filter(user=obj)
        return CompanyModel.objects.filter(employees__in=employee_instances).exists()

class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "telegram", "avatar")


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
        model = AddressContactPersonModel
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


class AddressSerializer(serializers.ModelSerializer):
    city = CitySerializer()
    contact_persons = AddressContactPersonSerializer(many=True)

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
            "contact_persons",
        )


class AddressCreateSerializer(serializers.ModelSerializer):
    contact_persons = AddressContactPersonSerializer(many=True)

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
            "contact_persons",
        )

    def create(self, validated_data):
        contact_persons = validated_data.pop("contact_persons")
        address = AddressModel.objects.create(**validated_data)
        for contact_person in contact_persons:
            AddressContactPersonModel.objects.create(address=address, **contact_person)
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
