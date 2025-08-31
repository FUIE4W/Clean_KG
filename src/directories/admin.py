from django.contrib import admin
from modeltranslation.admin import TranslationAdmin, TranslationTabularInline
from mptt.admin import DraggableMPTTAdmin

from app.admin import ModelAdmin
from directories.models import (
    CategoryModel,
    CityModel,
    ItemOfExpenditureModel,
    KeyModel,
    KeyValueModel,
    OrderTypeModel,
    ServiceModel,
    ServicesAdditionalDetailsModel,
    ServicesAdditionalDetailsSelectionModel,
    TypeOfAppealModel,
    TypeOfRoomModel,
)


class CityAdmin(TranslationAdmin):
    list_display = ("name_ru", "name_ky", "name_en")
    search_fields = ("name_ru", "name_ky", "name_en")
    ordering = ("name",)
    fieldsets = ((None, {"fields": ("name", "slug")}),)
    prepopulated_fields = {"slug": ("name",)}

    class Media:
        js = (
            "https://ajax.googleapis.com/ajax/libs/jquery/1.9.1/jquery.min.js",
            "https://ajax.googleapis.com/ajax/libs/jqueryui/1.10.2/jquery-ui.min.js",
            "modeltranslation/js/tabbed_translation_fields.js",
        )
        css = {
            "screen": ("modeltranslation/css/tabbed_translation_fields.css",),
        }


class CategoryAdmin(DraggableMPTTAdmin, TranslationAdmin):
    list_display = ("tree_actions", "name_ru", "name_ky", "name_en")
    search_fields = ("name_ru", "name_ky", "name_en")
    list_display_links = ("name_ru",)
    prepopulated_fields = {"slug": ("name_ru",)}

    class Media:
        js = (
            "https://ajax.googleapis.com/ajax/libs/jquery/1.9.1/jquery.min.js",
            "https://ajax.googleapis.com/ajax/libs/jqueryui/1.10.2/jquery-ui.min.js",
            "modeltranslation/js/tabbed_translation_fields.js",
        )
        css = {
            "screen": ("modeltranslation/css/tabbed_translation_fields.css",),
        }


class ServiceAdmin(TranslationAdmin):
    list_display = (
        "name",
        "category",
    )
    search_fields = ("name",)
    list_filter = (
        "category",
        "company_services__reservation_services__reservation__status",
        "company_services__company__name",
    )
    ordering = ("name",)
    prepopulated_fields = {"slug": ("name_ru",)}

    class Media:
        js = (
            "https://ajax.googleapis.com/ajax/libs/jquery/1.9.1/jquery.min.js",
            "https://ajax.googleapis.com/ajax/libs/jqueryui/1.10.2/jquery-ui.min.js",
            "modeltranslation/js/tabbed_translation_fields.js",
        )
        css = {
            "screen": ("modeltranslation/css/tabbed_translation_fields.css",),
        }


class KeyAdmin(admin.ModelAdmin):
    list_display = ("name",)

    def has_delete_permission(self, request, obj=None):
        return False


class KeyValueAdmin(admin.ModelAdmin):
    list_display = ("key", "name_ru", "name_ky", "name_en")
    list_editable = ("name_ru", "name_ky", "name_en")
    readonly_fields = ["key"]
    search_fields = ["key__name", "name_ru", "name_ky", "name_en"]

    def has_add_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class TypeOfRoomAdmin(TranslationAdmin):
    list_display = ("id", "name")

    class Media:
        js = (
            "https://ajax.googleapis.com/ajax/libs/jquery/1.9.1/jquery.min.js",
            "https://ajax.googleapis.com/ajax/libs/jqueryui/1.10.2/jquery-ui.min.js",
            "modeltranslation/js/tabbed_translation_fields.js",
        )
        css = {
            "screen": ("modeltranslation/css/tabbed_translation_fields.css",),
        }


class ServicesAdditionalDetailsSelectionInline(TranslationTabularInline):
    model = ServicesAdditionalDetailsSelectionModel
    extra = 1


class ServicesAdditionalDetailsAdmin(TranslationAdmin):
    inlines = [ServicesAdditionalDetailsSelectionInline]
    list_display = ("id", "name")

    class Media:
        js = (
            "https://ajax.googleapis.com/ajax/libs/jquery/1.9.1/jquery.min.js",
            "https://ajax.googleapis.com/ajax/libs/jqueryui/1.10.2/jquery-ui.min.js",
            "modeltranslation/js/tabbed_translation_fields.js",
        )
        css = {
            "screen": ("modeltranslation/css/tabbed_translation_fields.css",),
        }


class TypeOfAppealModelAdmin(TranslationAdmin):
    list_display = ("id", "name", "by_default")

    class Media:
        js = (
            "https://ajax.googleapis.com/ajax/libs/jquery/1.9.1/jquery.min.js",
            "https://ajax.googleapis.com/ajax/libs/jqueryui/1.10.2/jquery-ui.min.js",
            "modeltranslation/js/tabbed_translation_fields.js",
        )
        css = {
            "screen": ("modeltranslation/css/tabbed_translation_fields.css",),
        }


class OrderTypeModelAdmin(TranslationAdmin):
    list_display = ("id", "name")

    class Media:
        js = (
            "https://ajax.googleapis.com/ajax/libs/jquery/1.9.1/jquery.min.js",
            "https://ajax.googleapis.com/ajax/libs/jqueryui/1.10.2/jquery-ui.min.js",
            "modeltranslation/js/tabbed_translation_fields.js",
        )
        css = {
            "screen": ("modeltranslation/css/tabbed_translation_fields.css",),
        }


class ItemOfExpenditureAdmin(DraggableMPTTAdmin, TranslationAdmin):
    list_display = ("tree_actions", "name_ru", "name_ky", "name_en")
    search_fields = ("name_ru", "name_ky", "name_en")
    list_display_links = ("name_ru",)

    class Media:
        js = (
            "https://ajax.googleapis.com/ajax/libs/jquery/1.9.1/jquery.min.js",
            "https://ajax.googleapis.com/ajax/libs/jqueryui/1.10.2/jquery-ui.min.js",
            "modeltranslation/js/tabbed_translation_fields.js",
        )
        css = {
            "screen": ("modeltranslation/css/tabbed_translation_fields.css",),
        }


admin.site.register(CityModel, CityAdmin)
admin.site.register(CategoryModel, CategoryAdmin)
admin.site.register(ServiceModel, ServiceAdmin)
admin.site.register(KeyModel, KeyAdmin)
admin.site.register(KeyValueModel, KeyValueAdmin)
admin.site.register(TypeOfRoomModel, TypeOfRoomAdmin)
admin.site.register(ServicesAdditionalDetailsModel, ServicesAdditionalDetailsAdmin)
admin.site.register(TypeOfAppealModel, TypeOfAppealModelAdmin)
admin.site.register(OrderTypeModel, OrderTypeModelAdmin)
admin.site.register(ItemOfExpenditureModel, ItemOfExpenditureAdmin)
