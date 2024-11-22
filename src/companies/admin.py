from django.contrib import admin

from app.admin import ModelAdmin
from companies.models import CompanyModel, FaqModel, SocialNetworkModel, GalleryModel, CompanyServiceModel, \
    WorkingHoursModel


class CompanyAdmin(ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    prepopulated_fields = {'slug': ('name',)}


class FaqAdmin(ModelAdmin):
    list_display = ("id", "question")


class SocialNetworkAdmin(ModelAdmin):
    list_display = ("social_network", "link")


class GalleryAdmin(ModelAdmin):
    list_display = ("id", "company__name")


class CompanyServiceAdmin(ModelAdmin):
    list_display = ("id", "service__name", "company__name" , "price", "unit" )
    list_filter = ("company",)


class WorkingHoursAdmin(ModelAdmin):
    list_display = ("id", "company__name", "day", "start_time", "end_time")


admin.site.register(CompanyModel, CompanyAdmin)
admin.site.register(FaqModel, FaqAdmin)
admin.site.register(SocialNetworkModel, SocialNetworkAdmin)
admin.site.register(GalleryModel, GalleryAdmin)
admin.site.register(CompanyServiceModel, CompanyServiceAdmin)
admin.site.register(WorkingHoursModel, WorkingHoursAdmin)
