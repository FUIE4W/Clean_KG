from django.contrib import admin

from app.admin import ModelAdmin
from pages.models import MainPageModel


class MainPageAdmin(ModelAdmin):
    list_display = ["id", "created"]


admin.site.register(MainPageModel, MainPageAdmin)
