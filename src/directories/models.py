from django.db import models
from django.utils.translation import gettext_lazy as _

from app.models import TimestampedModel


class CityModel(TimestampedModel):
    name = models.CharField(verbose_name=_("Название"), max_length=1024)

    class Meta:
        verbose_name = _("Город")
        verbose_name_plural = _("Город")
        db_table = "cities"

    def __str__(self):
        return self.name
