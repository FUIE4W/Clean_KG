from django.contrib import admin
from modeltranslation.admin import TranslationAdmin

from app.admin import ModelAdmin
from companies.forms import (
    CompanyForm,
    CompanyServiceForm,
    CounterPartyForm,
    FaqForm,
    WorkingHoursForm,
)
from companies.models import (
    CompanyModel,
    CompanyNumbersModel,
    CompanyServiceModel,
    CompanySettingModel,
    CounterPartyModel,
    FaqModel,
    GalleryModel,
    SocialNetworkModel,
    WorkingHoursModel,
)


class CompanyNumbersInline(admin.TabularInline):
    model = CompanyNumbersModel
    extra = 1


class CompanySettingInline(admin.TabularInline):
    model = CompanySettingModel
    extra = 1


class CompanyAdmin(TranslationAdmin):
    inlines = [CompanySettingInline, CompanyNumbersInline]
    form = CompanyForm
    list_display = ("name",)
    search_fields = ("name",)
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


class FaqAdmin(TranslationAdmin):
    list_display = ("id", "question")
    form = FaqForm
    list_filter = ("company__name",)
    search_fields = ("company__name", "company__phone")

    class Media:
        js = (
            "https://ajax.googleapis.com/ajax/libs/jquery/1.9.1/jquery.min.js",
            "https://ajax.googleapis.com/ajax/libs/jqueryui/1.10.2/jquery-ui.min.js",
            "modeltranslation/js/tabbed_translation_fields.js",
        )
        css = {
            "screen": ("modeltranslation/css/tabbed_translation_fields.css",),
        }


class SocialNetworkAdmin(ModelAdmin):
    list_display = ("social_network", "link")
    list_filter = ("company__name",)
    search_fields = ("company__name",)


class GalleryAdmin(ModelAdmin):
    list_display = ("id", "company__name")
    search_fields = ("company__name",)


class CompanyServiceAdmin(ModelAdmin):
    form = CompanyServiceForm
    list_display = (
        "id",
        "service__name",
        "service__category__name",
        "company__name",
        "price",
        "unit",
    )
    list_filter = ("company", "service__category__name")
    search_fields = ("company__name", "typeof_rooms__name")


class WorkingHoursAdmin(ModelAdmin):
    list_display = ("id", "company__name", "day", "start_time", "end_time")
    form = WorkingHoursForm
    search_fields = ("company__name",)


class CounterPartAdmin(ModelAdmin):
    list_display = ("id", "inn", "phone", "is_blacklisted")
    search_fields = ("inn", "phone", "company__name")
    form = CounterPartyForm


admin.site.register(CompanyModel, CompanyAdmin)
admin.site.register(FaqModel, FaqAdmin)
admin.site.register(SocialNetworkModel, SocialNetworkAdmin)
admin.site.register(GalleryModel, GalleryAdmin)
admin.site.register(CompanyServiceModel, CompanyServiceAdmin)
admin.site.register(WorkingHoursModel, WorkingHoursAdmin)
admin.site.register(CounterPartyModel, CounterPartAdmin)
