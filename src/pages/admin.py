from django.contrib import admin
from modeltranslation.admin import TranslationAdmin

from app.admin import ModelAdmin
from pages.models import MainPageModel, PrivacyPolicyModel, SoglasieModel


class MainPageAdmin(ModelAdmin):
    list_display = ["id", "created"]


class SoglasieAdmin(TranslationAdmin):
    list_display = ["id", "created"]

    class Media:
        js = (
            "https://ajax.googleapis.com/ajax/libs/jquery/1.9.1/jquery.min.js",
            "https://ajax.googleapis.com/ajax/libs/jqueryui/1.10.2/jquery-ui.min.js",
            "modeltranslation/js/tabbed_translation_fields.js",
        )
        css = {
            "screen": ("modeltranslation/css/tabbed_translation_fields.css",),
        }


class PrivacyPolicyAdmin(TranslationAdmin):
    list_display = ["id", "created"]

    class Media:
        js = (
            "https://ajax.googleapis.com/ajax/libs/jquery/1.9.1/jquery.min.js",
            "https://ajax.googleapis.com/ajax/libs/jqueryui/1.10.2/jquery-ui.min.js",
            "modeltranslation/js/tabbed_translation_fields.js",
        )
        css = {
            "screen": ("modeltranslation/css/tabbed_translation_fields.css",),
        }


admin.site.register(MainPageModel, MainPageAdmin)
admin.site.register(SoglasieModel, SoglasieAdmin)
admin.site.register(PrivacyPolicyModel, PrivacyPolicyAdmin)
