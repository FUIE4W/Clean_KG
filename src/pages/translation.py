from modeltranslation.translator import TranslationOptions, register

from pages.models import PrivacyPolicyModel, SoglasieModel


@register(SoglasieModel)
class SoglasieTranslationOptions(TranslationOptions):
    fields = ("text",)


@register(PrivacyPolicyModel)
class PrivacyPolicyTranslationOptions(TranslationOptions):
    fields = ("text",)
