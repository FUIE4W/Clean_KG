from django.contrib import admin

from app.admin import ModelAdmin
from directories.models import CityModel


class CityAdmin(ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    list_filter = ("name",)
    ordering = ("name",)
    fieldsets = (
        (None, {"fields": ("name",)}),
    )


admin.site.register(CityModel, CityAdmin)
