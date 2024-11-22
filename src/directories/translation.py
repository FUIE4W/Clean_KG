from modeltranslation.translator import register, TranslationOptions

from directories.models import CategoryModel, ServiceModel, TypeOfRoomModel, ServicesAdditionalDetailsModel, \
    ServicesAdditionalDetailsSelectionModel


@register(CategoryModel)
class CategoryTranslationOptions(TranslationOptions):
    fields = ('name',)


@register(ServiceModel)
class ServiceTranslationOptions(TranslationOptions):
    fields = ('name',)


@register(TypeOfRoomModel)
class TypeOfRoomTranslationOptions(TranslationOptions):
    fields = ('name',)

@register(ServicesAdditionalDetailsModel)
class ServicesAdditionalDetailsTranslationOptions(TranslationOptions):
    fields = ('name', 'description')

@register(ServicesAdditionalDetailsSelectionModel)
class ServicesAdditionalDetailsSelectionTranslationOptions(TranslationOptions):
    fields = ('name',)

