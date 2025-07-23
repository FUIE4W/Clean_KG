from modeltranslation.translator import TranslationOptions, register

from pages.models import SoglasieModel, PrivacyPolicyModel


@register(SoglasieModel)
class SoglasieTranslationOptions(TranslationOptions):
    fields = ("text",)


@register(PrivacyPolicyModel)
class PrivacyPolicyTranslationOptions(TranslationOptions):
    fields = ("text",)
