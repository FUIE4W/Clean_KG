from django.db import models
from django.utils.translation import gettext_lazy as _


class RoleChoices(models.TextChoices):
    IS_OWNER = "is_owner", _("is owner")
    IS_EMPLOYEE = "is_employee", _("is employee")
    IS_EXECUTOR = "is_executor", _("is executor")
    IS_CLIENT = "is_client", _("is client")
