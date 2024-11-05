from django.contrib import admin
from mptt.admin import DraggableMPTTAdmin

from app.admin import ModelAdmin
from directories.models import CityModel, CategoryModel


class CityAdmin(ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    ordering = ("name",)
    fieldsets = ((None, {"fields": ("name",)}),)


class CategoryAdmin(DraggableMPTTAdmin):
    list_display = ("tree_actions", "name",)
    search_fields = ("name",)
    list_display_links = ("name",)


admin.site.register(CityModel, CityAdmin)
admin.site.register(CategoryModel, CategoryAdmin)
