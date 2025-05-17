from modeltranslation.translator import register, TranslationOptions

from companies.models import FaqModel


@register(FaqModel)
class FaqTranslationOptions(TranslationOptions):
    fields = ("question", "answer")
