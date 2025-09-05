from modeltranslation.translator import TranslationOptions, register

from directories.models import (
    CategoryModel,
    CityModel,
    ItemOfExpenditureModel,
    OrderTypeModel,
    ServiceModel,
    ServicesAdditionalDetailsModel,
    ServicesAdditionalDetailsSelectionModel,
    TypeOfAppealModel,
    TypeOfRoomModel,
)


@register(CategoryModel)
class CategoryTranslationOptions(TranslationOptions):
    fields = ("name", "description")


@register(ServiceModel)
class ServiceTranslationOptions(TranslationOptions):
    fields = ("name", "description")


@register(TypeOfRoomModel)
class TypeOfRoomTranslationOptions(TranslationOptions):
    fields = ("name",)


@register(ServicesAdditionalDetailsModel)
class ServicesAdditionalDetailsTranslationOptions(TranslationOptions):
    fields = ("name", "description")


@register(ServicesAdditionalDetailsSelectionModel)
class ServicesAdditionalDetailsSelectionTranslationOptions(TranslationOptions):
    fields = ("name",)


@register(TypeOfAppealModel)
class TypeOfAppealTranslationOptions(TranslationOptions):
    fields = ("name",)


@register(OrderTypeModel)
class OrderTypeTranslationOptions(TranslationOptions):
    fields = ("name",)


@register(ItemOfExpenditureModel)
class ItemOfExpenditureTranslationOptions(TranslationOptions):
    fields = ("name",)


@register(CityModel)
class CityTranslationOptions(TranslationOptions):
    fields = ("name",)
