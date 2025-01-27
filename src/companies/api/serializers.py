from django.db import IntegrityError
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from taggit.serializers import TagListSerializerField

from companies.models import (
    CompanyModel,
    FaqModel,
    SocialNetworkModel,
    GalleryModel,
    CompanyServiceModel,
    WorkingHoursModel,
    CounterPartyModel,
    CompanyNumbersModel,
)
from directories.api.serializers import TypeOfRoomSerializer, CitySerializer, ServiceSerializer
from directories.models import CategoryModel
from employees.models import EmployeeModel


class CompanyNumbersSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyNumbersModel
        fields = ("id", "phone_number")


class CompanySerializer(serializers.ModelSerializer):
    equipment = TagListSerializerField()
    services = serializers.SerializerMethodField()
    is_favorite = serializers.SerializerMethodField()
    company_numbers = serializers.SerializerMethodField()
    city = CitySerializer()

    class Meta:
        model = CompanyModel
        fields = "__all__"

    def get_services(self, obj):
        return [
            {
                "id": service.service.id,
                "name_ru": service.service.name_ru,
                "name_en": service.service.name_en,
                "name_ky": service.service.name_ky,
            }
           for service in obj.services.all().order_by("-id")[:6]
        ]

    def get_is_favorite(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return obj.favorited_by.filter(user=request.user).exists()
        return False

    def get_company_numbers(self, obj):
        if obj.certified_company:
            return CompanyNumbersSerializer(instance=obj.company_numbers, many=True).data
        return []


class SocialNetworkSerializer(serializers.ModelSerializer):
    class Meta:
        model = SocialNetworkModel
        fields = ("id", "social_network", "link")


class GallerySerializer(serializers.ModelSerializer):
    class Meta:
        model = GalleryModel
        fields = ("id", "before_photo", "after_photo")


class CompanyCreateServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyServiceModel
        fields = ("id", "service", "unit", "price", "typeof_rooms")

        def create(self, validated_data):
            try:
                return CompanyServiceModel.objects.create(**validated_data)
            except IntegrityError:
                raise serializers.ValidationError(
                    _("Услуга компании с такими значениями полей Компания и Услуга уже существует."))


class CompanyUpdateServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyServiceModel
        fields = ("id", "unit", "price", "typeof_rooms")


class CompanyListServiceSerializer(serializers.ModelSerializer):
    service = ServiceSerializer()
    icon = serializers.ImageField(source="service.icon")
    typeof_rooms = TypeOfRoomSerializer(many=True)

    class Meta:
        model = CompanyServiceModel
        fields = ("id", "company", "service", "unit", "price", "typeof_rooms", "icon")


class WorkingHoursSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkingHoursModel
        fields = ("id", "day", "start_time", "end_time", "is_closed")


class WorkingHoursCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkingHoursModel
        fields = ("id", "day", "start_time", "end_time", "is_closed")

    def validate(self, data):
        if data['end_time'] <= data['start_time']:
            raise serializers.ValidationError(_("Укажите время окончания больше чем время начала"))
        return data

    def create(self, validated_data):
        try:
            return WorkingHoursModel.objects.create(**validated_data)
        except IntegrityError:
            raise serializers.ValidationError(_("Рабочее время с таким значениями День уже существует."))


class WorkingHoursUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkingHoursModel
        fields = ("id", "start_time", "end_time", "is_closed")

    def validate(self, data):
        if data['end_time'] <= data['start_time']:
            raise serializers.ValidationError(_("Укажите время окончания больше чем время начала"))
        return data


class EmployeeSerializer(serializers.ModelSerializer):
    is_favorite = serializers.SerializerMethodField()

    class Meta:
        model = EmployeeModel
        fields = ('id', 'first_name', 'last_name', 'avatar', 'is_favorite')

    def get_is_favorite(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return obj.favorited_by.filter(user=request.user).exists()
        return False


class CounterPartySerializer(serializers.ModelSerializer):
    class Meta:
        model = CounterPartyModel
        fields = (
            "id",
            "type_counterparty",
            "inn",
            "organization_name",
            "phone",
            "field_activity",
            "description",
            "is_blacklisted",
            "blacklist_reason",
        )


class CounterPartyCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CounterPartyModel
        fields = (
            "id",
            "type_counterparty",
            "inn",
            "organization_name",
            "phone",
            "field_activity",
            "description"
        )


class CounterPartyUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CounterPartyModel
        fields = (
            "id",
            "type_counterparty",
            "inn",
            "organization_name",
            "phone",
            "field_activity",
            "description",
            "is_blacklisted",
            "blacklist_reason"
        )

    def validate(self, data):
        if data.get("is_blacklisted") and not data.get("blacklist_reason"):
            raise serializers.ValidationError(
                {"blacklist_reason": "Необходимо указать причину для добавления в черный список."}
            )
        return data


class CompanyCategorySerializer(serializers.ModelSerializer):
    typeof_rooms = serializers.StringRelatedField(many=True)
    class Meta:
        model = CategoryModel
        fields = ("id", "typeof_rooms","name_ru", "name_ky", "name_en", "icon")


class FaqSerializer(serializers.ModelSerializer):
    class Meta:
        model = FaqModel
        fields = ("id", "question", "answer")
