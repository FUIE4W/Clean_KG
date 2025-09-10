from modeltranslation.translator import TranslationOptions, register

from blogs.models import PostModel


@register(PostModel)
class PostTranslationOptions(TranslationOptions):
    fields = ("title", "content")
