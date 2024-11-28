from django.db import models
from django.utils.translation import gettext_lazy as _
from mptt.models import MPTTModel, TreeForeignKey

from app.models import TimestampedModel
from directories.media_path import category_icon_upload_path, service_icon_upload_path
from directories.validate import validate_svg


class CityModel(TimestampedModel):
    name = models.CharField(verbose_name=_("Название"), max_length=1024)

    class Meta:
        verbose_name = _("Город")
        verbose_name_plural = _("Город")
        db_table = "cities"

    def __str__(self):
        return self.name


class CategoryModel(MPTTModel, TimestampedModel):
    name = models.CharField(verbose_name=_("Название"), max_length=1024)
    icon = models.FileField(upload_to=category_icon_upload_path, validators=[validate_svg])
    parent = TreeForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')

    class Meta:
        verbose_name = _("Категория")
        verbose_name_plural = _("Категории")
        db_table = "categories"

    def __str__(self):
        return self.name


class ServiceModel(TimestampedModel):
    name = models.CharField(verbose_name=_("Название"), max_length=1024)
    icon = models.FileField(upload_to=service_icon_upload_path, validators=[validate_svg], null=True, blank=True)
    category = models.ForeignKey(
        CategoryModel,
        on_delete=models.CASCADE,
        related_name="services",
        verbose_name=_("Категория")
    )

    class Meta:
        verbose_name = _("Услуга")
        verbose_name_plural = _("Услуги")
        db_table = "services"

    def __str__(self):
        return self.name
