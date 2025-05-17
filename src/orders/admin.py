from django.contrib import admin

from app.admin import ModelAdmin
from orders.models import OrderModel


class OrderAdmin(ModelAdmin):
    list_display = ("id", "status", "foreman")


admin.site.register(OrderModel, OrderAdmin)
