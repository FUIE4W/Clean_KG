from modeltranslation.translator import TranslationOptions, register

from companies.models import CompanyModel, FaqModel


@register(FaqModel)
class FaqTranslationOptions(TranslationOptions):
    fields = ("question", "answer")


@register(CompanyModel)
class CompanyTranslationOptions(TranslationOptions):
    fields = ("description",)
