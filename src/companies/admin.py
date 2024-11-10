from django.contrib import admin

from app.admin import ModelAdmin
from companies.models import CompanyModel


class CompanyAdmin(ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    prepopulated_fields = {'slug': ('name',)}


admin.site.register(CompanyModel, CompanyAdmin)
