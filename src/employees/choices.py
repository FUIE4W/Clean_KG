from django.db import models
from django.utils.translation import gettext_lazy as _


class EmployeeRoleChoices(models.TextChoices):
    EMPLOYEE = "employee", _("Сотрудник")
    EXECUTOR = "executor", _("Исполнитель")
    ACCOUNTANT = "accountant", _("Бухгалтер")


