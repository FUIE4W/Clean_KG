from rest_framework import serializers
from taggit.models import Tag

from app.api.serializers import RecursiveField
from directories.models import (
    CategoryModel,
    CityModel,
    ItemOfExpenditureModel,
    KeyModel,
    KeyValueModel,
    OrderTypeModel,
    ServiceModel,
    ServicesAdditionalDetailsModel,
    ServicesAdditionalDetailsSelectionModel,
    TypeOfAppealModel,
    TypeOfRoomModel,
)


class CitySerializer(serializers.ModelSerializer):
    class Meta:
        model = CityModel
        fields = ("id", "name", "name_ru", "name_ky", "name_en", "slug")


class CategorySerializer(serializers.ModelSerializer):
    children = RecursiveField(many=True)

    class Meta:
        model = CategoryModel
        fields = (
            "id",
            "name_ru",
            "name_ky",
            "name_en",
            "icon",
            "children",
            "additionally",
            "slug",
            "description_ru",
            "description_ky",
            "description_en",
        )


class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceModel
        fields = (
            "id",
            "name_ru",
            "name_ky",
            "name_en",
            "icon",
            "unit",
            "slug",
            "description_ru",
            "description_ky",
            "description_en",
        )


class ServiceAllSerializer(serializers.ModelSerializer):
    min_price = serializers.SerializerMethodField()
    max_price = serializers.SerializerMethodField()
    category_id = serializers.IntegerField(source="category.id", read_only=True)

    class Meta:
        model = ServiceModel
        fields = (
            "id",
            "name_ru",
            "name_ky",
            "name_en",
            "icon",
            "min_price",
            "max_price",
            "category_id",
            "slug",
            "description_ru",
            "description_ky",
            "description_en",
        )

    def get_min_price(self, obj):
        return obj.company_services.all().order_by("price").first().price

    def get_max_price(self, obj):
        return obj.company_services.all().order_by("-price").first().price


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ("id", "name")


class KeyValueSerializer(serializers.ModelSerializer):
    class Meta:
        model = KeyValueModel
        fields = ("name_ru", "name_ky", "name_en")


class TranslateSerializer(serializers.ModelSerializer):
    key_values = KeyValueSerializer(read_only=True)

    class Meta:
        model = KeyModel
        fields = ("id", "name", "key_values")


class TypeOfRoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = TypeOfRoomModel
        fields = ("id", "name_ru", "name_ky", "name_en")


class ServicesAdditionalDetailsSelectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServicesAdditionalDetailsSelectionModel
        fields = ("id", "name_ru", "name_ky", "name_en")


class ServicesAdditionalDetailsSerializer(serializers.ModelSerializer):
    selections = ServicesAdditionalDetailsSelectionSerializer(many=True)

    class Meta:
        model = ServicesAdditionalDetailsModel
        fields = (
            "id",
            "name_ru",
            "name_ky",
            "name_en",
            "description_ru",
            "description_ky",
            "description_en",
            "selections",
        )


class CategoriesAllSerializer(serializers.ModelSerializer):
    class Meta:
        model = CategoryModel
        fields = (
            "id",
            "name_ru",
            "name_ky",
            "name_en",
            "icon",
            "additionally",
            "slug",
            "description_ru",
            "description_ky",
            "description_en",
        )


class TypeOfAppealSerializer(serializers.ModelSerializer):
    class Meta:
        model = TypeOfAppealModel
        fields = ("id", "name", "by_default")


class OrderTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderTypeModel
        fields = ("id", "name")


class ItemOfExpenditureSerializer(serializers.ModelSerializer):
    children = RecursiveField(many=True)

    class Meta:
        model = ItemOfExpenditureModel
        fields = ("id", "name_ru", "name_ky", "name_en", "children")
