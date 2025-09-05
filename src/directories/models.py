from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils.translation import gettext_lazy as _
from mptt.models import MPTTModel, TreeForeignKey

from app.models import TimestampedModel
from companies.choices import UnitChoices
from directories.media_path import category_icon_upload_path, service_icon_upload_path
from directories.validate import validate_svg


class CityModel(TimestampedModel):
    name = models.CharField(verbose_name=_("Название"), max_length=1024)
    slug = models.SlugField(max_length=255, verbose_name=_("Слаг"), unique=True)

    class Meta:
        verbose_name = _("Город")
        verbose_name_plural = _("Город")
        db_table = "cities"

    def __str__(self):
        return self.name


class TypeOfRoomModel(TimestampedModel):
    name = models.CharField(verbose_name=_("Название"), max_length=1024)

    class Meta:
        verbose_name = _("Тип помещения ")
        verbose_name_plural = _("Тип помещения ")
        db_table = "typeof_rooms"

    def __str__(self):
        return self.name


class CategoryModel(MPTTModel, TimestampedModel):
    name = models.CharField(verbose_name=_("Название"), max_length=1024)
    icon = models.FileField(upload_to=category_icon_upload_path, validators=[validate_svg])
    parent = TreeForeignKey(
        "self", on_delete=models.CASCADE, null=True, blank=True, related_name="children"
    )
    typeof_rooms = models.ManyToManyField(
        TypeOfRoomModel, related_name="categories", verbose_name=_("Тип помещения"), blank=True
    )
    additionally = models.BooleanField(default=False, verbose_name=_("Дополнительно"))
    slug = models.SlugField(max_length=255, verbose_name=_("Слаг"), unique=True)
    description = models.TextField(null=True, blank=True, verbose_name=_("Описание"))

    class Meta:
        verbose_name = _("Категория")
        verbose_name_plural = _("Категории")
        db_table = "categories"

    def __str__(self):
        return self.name


class ServiceModel(TimestampedModel):
    name = models.CharField(verbose_name=_("Название"), max_length=1024)
    icon = models.FileField(
        upload_to=service_icon_upload_path, validators=[validate_svg], null=True, blank=True
    )
    category = models.ForeignKey(
        CategoryModel,
        on_delete=models.CASCADE,
        related_name="services",
        verbose_name=_("Категория"),
    )
    unit = models.CharField(
        max_length=255,
        choices=UnitChoices.choices,
        default=UnitChoices.M2,
        verbose_name=_("Единица измерения"),
    )
    typeof_rooms = models.ManyToManyField(
        TypeOfRoomModel, related_name="services", verbose_name=_("Тип помещения"), blank=True
    )
    slug = models.SlugField(max_length=255, verbose_name=_("Слаг"), unique=True)
    description = models.TextField(null=True, blank=True, verbose_name=_("Описание"))

    class Meta:
        verbose_name = _("Услуга")
        verbose_name_plural = _("Услуги")
        db_table = "services"

    def __str__(self):
        return self.name


class KeyModel(models.Model):
    name = models.CharField(max_length=255, verbose_name=_("Наименование"))

    class Meta:
        verbose_name = _("Ключ")
        verbose_name_plural = _("Ключи")

    def __str__(self):
        return self.name


class KeyValueModel(models.Model):
    key = models.OneToOneField(KeyModel, on_delete=models.CASCADE, related_name="key_values")
    name_ru = models.TextField(verbose_name=_("Название на русском"))
    name_ky = models.TextField(verbose_name=_("Название на кыргызском"))
    name_en = models.TextField(verbose_name=_("Название на латинице"))

    class Meta:
        verbose_name = _("Перевод")
        verbose_name_plural = _("Переводы")

    def __str__(self):
        return self.key.name


@receiver(post_save, sender=KeyModel)
def create_key_value(sender, instance, created, **kwargs):
    if created:
        KeyValueModel.objects.create(key=instance)


class ServicesAdditionalDetailsModel(TimestampedModel):
    name = models.CharField(verbose_name=_("Название"), max_length=1024)
    description = models.TextField(blank=True, null=True, verbose_name=_("Описание"))

    class Meta:
        verbose_name = _("Дополнительная деталь услуг")
        verbose_name_plural = _("Дополнительные детали услуг")
        db_table = "services_additional_details"

    def __str__(self):
        return self.name


class ServicesAdditionalDetailsSelectionModel(TimestampedModel):
    additional_details = models.ForeignKey(
        ServicesAdditionalDetailsModel,
        on_delete=models.CASCADE,
        related_name="selections",
        verbose_name=_("Услуги и дополнительные детали выбора"),
    )
    name = models.CharField(verbose_name=_("Название"), max_length=1024)

    class Meta:
        verbose_name = _("Выбор дополнительной детали")
        verbose_name_plural = _("Выборы дополнительных деталей")
        db_table = "services_additional_details_selection"

    def __str__(self):
        return self.name


class TypeOfAppealModel(TimestampedModel):
    name = models.CharField(verbose_name=_("Название"), max_length=1024)
    by_default = models.BooleanField(default=False, verbose_name=_("По умолчанию"))

    class Meta:
        verbose_name = _("Тип обращения")
        verbose_name_plural = _("Типы обращения")
        db_table = "types_of_appeal"

    def __str__(self):
        return self.name


class OrderTypeModel(TimestampedModel):
    name = models.CharField(verbose_name=_("Название"), max_length=1024)

    class Meta:
        verbose_name = _("Тип заказа")
        verbose_name_plural = _("Типы заказа")
        db_table = "order_types"

    def __str__(self):
        return self.name


class ItemOfExpenditureModel(MPTTModel, TimestampedModel):
    name = models.CharField(verbose_name=_("Название"), max_length=1024)
    parent = TreeForeignKey(
        "self", on_delete=models.CASCADE, null=True, blank=True, related_name="children"
    )

    class Meta:
        verbose_name = _("Статья расходов")
        verbose_name_plural = _("Статьи расходов")
        db_table = "items_of_expenditure"

    def __str__(self):
        return self.name
