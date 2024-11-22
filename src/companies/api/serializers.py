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
)
from directories.api.serializers import TypeOfRoomSerializer
from employees.models import EmployeeModel


class CompanySerializer(serializers.ModelSerializer):
    equipment = TagListSerializerField()
    services = serializers.SerializerMethodField()

    class Meta:
        model = CompanyModel
        fields = "__all__"

    def get_services(self, obj):
        return [service.service.name for service in obj.services.all().order_by("-id")[:6]]


class FaqSerializer(serializers.ModelSerializer):
    class Meta:
        model = FaqModel
        fields = ("id", "question", "answer")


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
    service = serializers.StringRelatedField(source="service.name")
    icon = serializers.StringRelatedField(source="service.icon")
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
    class Meta:
        model = EmployeeModel
        fields = ('id', 'first_name', 'last_name', 'avatar')
