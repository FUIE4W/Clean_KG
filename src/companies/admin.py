from django.contrib import admin

from app.admin import ModelAdmin
from companies.models import CompanyModel, FaqModel, SocialNetworkModel


class CompanyAdmin(ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    prepopulated_fields = {'slug': ('name',)}


class FaqAdmin(ModelAdmin):
    list_display = ("id", "question")

class SocialNetworkAdmin(ModelAdmin):
    list_display = ("social_network", "link")

admin.site.register(CompanyModel, CompanyAdmin)
admin.site.register(FaqModel, FaqAdmin)
admin.site.register(SocialNetworkModel, SocialNetworkAdmin)