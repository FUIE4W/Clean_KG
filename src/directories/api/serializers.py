from rest_framework import serializers
from taggit.models import Tag
from app.api.serializers import RecursiveField
from directories.models import CityModel, CategoryModel, ServiceModel


class CitySerializer(serializers.ModelSerializer):
    class Meta:
        model = CityModel
        fields = ("id", "name")


class CategorySerializer(serializers.ModelSerializer):
    children = RecursiveField(many=True)

    class Meta:
        model = CategoryModel
        fields = ("id", "name_ru", "name_ky", "name_en", "icon", "children")


class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceModel
        fields = ("id", "name_ru", "name_ky", "name_en", "icon")


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ("id", "name")
