from modeltranslation.translator import register, TranslationOptions

from directories.models import CategoryModel, ServiceModel


@register(CategoryModel)
class CategoryTranslationOptions(TranslationOptions):
    fields = ('name',)


@register(ServiceModel)
class ServiceTranslationOptions(TranslationOptions):
    fields = ('name',)
