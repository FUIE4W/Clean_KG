from django.contrib import admin

from app.admin import ModelAdmin
from companies.models import CompanyModel, FaqModel


class CompanyAdmin(ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    prepopulated_fields = {'slug': ('name',)}


class FaqAdmin(ModelAdmin):
    list_display = ("id", "question")


admin.site.register(CompanyModel, CompanyAdmin)
admin.site.register(FaqModel, FaqAdmin)
