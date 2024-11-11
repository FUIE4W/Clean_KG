from django.contrib import admin

from app.admin import ModelAdmin
from employees.models import EmployeeModel


class EmployeeAdmin(ModelAdmin):
    list_display = ("first_name", "inn", "phone", "is_blacklist", "is_active")
    search_fields = ("first_name", "last_name", "patronymic", "inn", "phone")


admin.site.register(EmployeeModel, EmployeeAdmin)
