from modeltranslation.translator import TranslationOptions, register

from companies.models import FaqModel


@register(FaqModel)
class FaqTranslationOptions(TranslationOptions):
    fields = ("question", "answer")
