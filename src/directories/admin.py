from django.contrib import admin
from modeltranslation.admin import TranslationAdmin
from mptt.admin import DraggableMPTTAdmin

from app.admin import ModelAdmin
from directories.models import CityModel, CategoryModel, ServiceModel


class CityAdmin(ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    ordering = ("name",)
    fieldsets = ((None, {"fields": ("name",)}),)


class CategoryAdmin(DraggableMPTTAdmin, TranslationAdmin):
    list_display = ("tree_actions", "name",)
    search_fields = ("name",)
    list_display_links = ("name",)

    class Media:
        js = (
            'https://ajax.googleapis.com/ajax/libs/jquery/1.9.1/jquery.min.js',
            'https://ajax.googleapis.com/ajax/libs/jqueryui/1.10.2/jquery-ui.min.js',
            'modeltranslation/js/tabbed_translation_fields.js',
        )
        css = {
            'screen': ('modeltranslation/css/tabbed_translation_fields.css',),
        }


class ServiceAdmin(TranslationAdmin):
    list_display = ("name", "category",)
    search_fields = ("name",)
    list_filter = ("category",)
    ordering = ("name",)

    class Media:
        js = (
            'https://ajax.googleapis.com/ajax/libs/jquery/1.9.1/jquery.min.js',
            'https://ajax.googleapis.com/ajax/libs/jqueryui/1.10.2/jquery-ui.min.js',
            'modeltranslation/js/tabbed_translation_fields.js',
        )
        css = {
            'screen': ('modeltranslation/css/tabbed_translation_fields.css',),
        }


admin.site.register(CityModel, CityAdmin)
admin.site.register(CategoryModel, CategoryAdmin)
admin.site.register(ServiceModel, ServiceAdmin)
