from django.db import models
from django.utils.translation import gettext_lazy as _


class FavoriteChoices(models.TextChoices):
    COMPANY = "company", _("Company")
    EMPLOYEE = "employee", _("Employee")
