from django.contrib import admin
from modeltranslation.admin import TranslationAdmin

from blogs.models import PostModel


class PostAdmin(TranslationAdmin):
    list_display = ("title_ru", "title_ky", "title_en")
    search_fields = ("title_ky", "title_ru", "title_en")
    prepopulated_fields = {"slug": ("title_ru",)}

    class Media:
        js = (
            "https://ajax.googleapis.com/ajax/libs/jquery/3.7.1/jquery.min.js",
            "https://ajax.googleapis.com/ajax/libs/jqueryui/1.14.1/jquery-ui.min.js",
            "modeltranslation/js/tabbed_translation_fields.js",
        )
        css = {
            "screen": ("modeltranslation/css/tabbed_translation_fields.css",),
        }


admin.site.register(PostModel, PostAdmin)
