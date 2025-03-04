from django.contrib import admin
from django_admin_listfilter_dropdown.filters import DropdownFilter, RelatedDropdownFilter

from app.admin import ModelAdmin
from companies.forms import CompanyForm, CompanyServiceForm, WorkingHoursForm, FaqForm, CounterPartyForm
from companies.models import (
    CompanyModel,
    FaqModel,
    SocialNetworkModel,
    GalleryModel,
    CompanyServiceModel,
    WorkingHoursModel,
    CounterPartyModel,
    CompanyNumbersModel
)


class CompanyNumbersInline(admin.TabularInline):
    model = CompanyNumbersModel
    extra = 1


class CompanyAdmin(ModelAdmin):
    inlines = [CompanyNumbersInline]
    form = CompanyForm
    list_display = ("name",)
    search_fields = ("name",)
    prepopulated_fields = {'slug': ('name',)}


class FaqAdmin(ModelAdmin):
    list_display = ("id", "question")
    form = FaqForm


class SocialNetworkAdmin(ModelAdmin):
    list_display = ("social_network", "link")


class GalleryAdmin(ModelAdmin):
    list_display = ("id", "company__name")


class CompanyServiceAdmin(ModelAdmin):
    form = CompanyServiceForm
    list_display = ("id", "service__name", "service__category__name" ,"company__name", "price", "unit")
    list_filter = (
        ("company", RelatedDropdownFilter),
        ("service__category__name", DropdownFilter),
    )


class WorkingHoursAdmin(ModelAdmin):
    list_display = ("id", "company__name", "day", "start_time", "end_time")
    form = WorkingHoursForm


class CounterPartAdmin(ModelAdmin):
    list_display = (
        "id",
        "inn",
        "phone",
        "is_blacklisted"
    )
    search_fields = ("inn", "phone")
    form = CounterPartyForm


admin.site.register(CompanyModel, CompanyAdmin)
admin.site.register(FaqModel, FaqAdmin)
admin.site.register(SocialNetworkModel, SocialNetworkAdmin)
admin.site.register(GalleryModel, GalleryAdmin)
admin.site.register(CompanyServiceModel, CompanyServiceAdmin)
admin.site.register(WorkingHoursModel, WorkingHoursAdmin)
admin.site.register(CounterPartyModel, CounterPartAdmin)
