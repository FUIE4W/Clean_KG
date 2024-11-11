from rest_framework import serializers
from taggit.serializers import TagListSerializerField

from companies.models import (
    CompanyModel,
    FaqModel,
    SocialNetworkModel,
    GalleryModel,
    CompanyServiceModel,
    WorkingHoursModel,
)
from employees.models import EmployeeModel


class CompanySerializer(serializers.ModelSerializer):
    equipment = TagListSerializerField()

    class Meta:
        model = CompanyModel
        fields = "__all__"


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


class CompanyServiceSerializer(serializers.ModelSerializer):
    service = serializers.StringRelatedField(source="service.name")

    class Meta:
        model = CompanyServiceModel
        fields = ("id", "service", "unit", "price")


class WorkingHoursSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkingHoursModel
        fields = ("id", "day", "start_time", "end_time", "is_closed")


class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmployeeModel
        fields = ('id', 'first_name', 'last_name', 'avatar')
