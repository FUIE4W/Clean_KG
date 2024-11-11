from rest_framework import serializers
from taggit.models import Tag
from app.api.serializers import RecursiveField
from directories.models import CityModel, CategoryModel, ServiceModel, KeyModel, KeyValueModel
from employees.models import EmployeeModel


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


class KeyValueSerializer(serializers.ModelSerializer):
    class Meta:
        model = KeyValueModel
        fields = ('name_ru', 'name_ky', 'name_en')


class TranslateSerializer(serializers.ModelSerializer):
    key_values = KeyValueSerializer(read_only=True)

    class Meta:
        model = KeyModel
        fields = ('id', 'name', 'key_values')


class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmployeeModel
        fields = ('id', 'first_name', 'last_name', 'avatar')