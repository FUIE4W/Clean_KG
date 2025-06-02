from django.contrib import admin

from app.admin import ModelAdmin
from notifications.models import NotificationModel


class NotificationAdmin(ModelAdmin):
    list_display = ("id", "user", "status")
    # readonly_fields = ("id", "user", "status")


admin.site.register(NotificationModel, NotificationAdmin)
