from modeltranslation.translator import register, TranslationOptions

from directories.api.viewsets import TypeOfRoomViewSet
from directories.models import CategoryModel, ServiceModel, TypeOfRoomModel


@register(CategoryModel)
class CategoryTranslationOptions(TranslationOptions):
    fields = ('name',)


@register(ServiceModel)
class ServiceTranslationOptions(TranslationOptions):
    fields = ('name',)


@register(TypeOfRoomModel)
class TypeOfRoomTranslationOptions(TranslationOptions):
    fields = ('name',)