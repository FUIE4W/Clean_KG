from django.core.validators import RegexValidator
from django.db import models
from django.utils.translation import gettext_lazy as _
from django_resized import ResizedImageField
from taggit.managers import TaggableManager

from app.models import TimestampedModel
from companies.choices import (
    CounterPartyCategoryChoices,
    CounterPartyChoices,
    SocialNetworkChoices,
    UnitChoices,
    WorkingHoursDayChoices,
)
from companies.media_path import (
    company_after_photo,
    company_background_photo_upload_path,
    company_before_photo,
    company_logo_upload_path,
)
from companies.ru_taggit import RuTaggedItem
from users.models import User


class CompanyModel(TimestampedModel):
    owner = models.ForeignKey("users.User", on_delete=models.CASCADE, related_name="companies")
    name = models.CharField(max_length=255, verbose_name=_("Название"))
    slug = models.SlugField(max_length=255, unique=True)
    description = models.TextField(blank=True, null=True, verbose_name=_("Описание"))
    website = models.URLField(max_length=255, blank=True, null=True, verbose_name=_("Сайт"))
    phone = models.CharField(max_length=255, blank=True, null=True, verbose_name=_("Телефон"))
    address = models.CharField(max_length=255, blank=True, null=True, verbose_name=_("Адрес"))
    email = models.EmailField(max_length=255, blank=True, null=True, verbose_name=_("Email"))
    logo = ResizedImageField(
        size=None,
        upload_to=company_logo_upload_path,
        blank=True,
        null=True,
        verbose_name=_("Логотип"),
    )
    background_photo = ResizedImageField(
        size=None,
        upload_to=company_background_photo_upload_path,
        blank=True,
        null=True,
        verbose_name=_("Фоновое фото"),
    )
    latitude = models.FloatField(blank=True, null=True, verbose_name=_("Широта"))
    longitude = models.FloatField(blank=True, null=True, verbose_name=_("Долгота"))
    certified_company = models.BooleanField(
        default=False, verbose_name=_("Сертифицированная компания")
    )
    equipment = TaggableManager(verbose_name=_("Оборудование"), blank=True, through=RuTaggedItem)
    city = models.ForeignKey(
        to="directories.CityModel",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
        related_name="companies",
        verbose_name=_("Город"),
    )

    class Meta:
        verbose_name = _("Компания")
        verbose_name_plural = _("Компании")
        db_table = "companies"

    def __str__(self):
        return self.name

    def is_employee(self, user: User) -> bool:
        return self.employees.filter(user=user, is_active=True).exists()


class FaqModel(TimestampedModel):
    company = models.ForeignKey(
        "companies.CompanyModel",
        on_delete=models.CASCADE,
        related_name="faqs",
        verbose_name=_("Компания"),
    )
    question = models.CharField(max_length=255, verbose_name=_("Вопрос"))
    answer = models.TextField(verbose_name=_("Ответ"))

    class Meta:
        verbose_name = _("Вопрос и ответ")
        verbose_name_plural = _("Вопросы и ответы")
        db_table = "faqs"

    def save(self, *args, **kwargs):
        if not self.pk and FaqModel.objects.filter(company=self.company).count() >= 5:
            from django.core.exceptions import ValidationError

            raise ValidationError(_("Нельзя создать больше 5 FAQ для одной компании."))
        super().save(*args, **kwargs)


class SocialNetworkModel(TimestampedModel):
    company = models.ForeignKey(
        to="companies.CompanyModel",
        on_delete=models.CASCADE,
        related_name="social_networks",
        verbose_name=_("Компания"),
    )
    social_network = models.CharField(
        max_length=25, choices=SocialNetworkChoices.choices, verbose_name=_("Социальная сеть")
    )
    link = models.URLField(max_length=200, verbose_name=_("Ссылка"))

    class Meta:
        verbose_name = _("Социальная сеть")
        verbose_name_plural = _("Социальные сети")
        db_table = "social_networks"

    def __str__(self):
        return self.get_social_network_display()


class CompanyServiceModel(TimestampedModel):
    company = models.ForeignKey(
        to="companies.CompanyModel",
        on_delete=models.CASCADE,
        related_name="services",
        verbose_name=_("Компания"),
    )
    service = models.ForeignKey(
        to="directories.ServiceModel",
        on_delete=models.CASCADE,
        verbose_name=_("Услуга"),
        related_name="company_services",
    )
    unit = models.CharField(
        max_length=255,
        choices=UnitChoices.choices,
        default=UnitChoices.UNIT,
        verbose_name=_("Единица измерения"),
    )
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name=_("Цена"))
    typeof_rooms = models.ManyToManyField(
        to="directories.TypeOfRoomModel",
        related_name="company_services",
        blank=True,
        verbose_name=_("Тип помещения"),
    )

    class Meta:
        verbose_name = _("Услуга компании")
        verbose_name_plural = _("Услуги компании")
        db_table = "company_services"
        unique_together = ("company", "service")

    def __str__(self):
        return self.service.name

    def save(self, *args, **kwargs):
        is_new = self._state.adding
        super().save(*args, **kwargs)
        if is_new:
            self.unit = self.service.unit
            self.save()

    @property
    def service_name(self):
        return self.service.name


class GalleryModel(TimestampedModel):
    company = models.ForeignKey(
        to="companies.CompanyModel",
        on_delete=models.CASCADE,
        related_name="galleries",
        verbose_name=_("Галерея"),
    )
    before_photo = ResizedImageField(
        size=None, upload_to=company_before_photo, verbose_name=_("Фото до")
    )
    after_photo = ResizedImageField(
        size=None, upload_to=company_after_photo, verbose_name=_("Фото после")
    )

    class Meta:
        verbose_name = _("Галерея")
        verbose_name_plural = _("Галереи")
        db_table = "galleries"


class WorkingHoursModel(models.Model):
    company = models.ForeignKey(
        to="companies.CompanyModel",
        on_delete=models.CASCADE,
        related_name="working_hours",
        verbose_name=_("Компания"),
    )
    day = models.CharField(
        max_length=10, choices=WorkingHoursDayChoices.choices, verbose_name=_("День")
    )
    start_time = models.TimeField(blank=True, null=True, verbose_name=_("Время начала"))
    end_time = models.TimeField(blank=True, null=True, verbose_name=_("Время окончания"))
    is_closed = models.BooleanField(default=False)

    class Meta:
        verbose_name = _("Рабочее время")
        verbose_name_plural = _("Рабочее время")
        db_table = "working_hours"
        unique_together = ("company", "day")

    def __str__(self):
        return (
            f"{self.get_day_display()}: {self.start_time} - {self.end_time}"
            if not self.is_closed
            else f"{self.get_day_display()}: Выходной"
        )


class CounterPartyModel(TimestampedModel):
    company = models.ForeignKey(
        to="companies.CompanyModel",
        on_delete=models.CASCADE,
        related_name="counter_parties",
        verbose_name=_("Компания"),
    )
    type_counterparty = models.CharField(
        max_length=12,
        choices=CounterPartyChoices.choices,
        verbose_name=_("Тип контрагента"),
        default=CounterPartyChoices.INDIVIDUAL,
    )
    inn = models.CharField(
        verbose_name=_("ИНН"),
        max_length=14,
        help_text="Введите 14 чисел",
        validators=[
            RegexValidator(regex=r"^\d{14}$", message=_("ИНН должен содержать ровно 14 цифр"))
        ],
    )
    organization_name = models.CharField(
        max_length=255, verbose_name=_("Название организаций"), blank=True, null=True
    )
    phone = models.CharField(max_length=255, blank=True, null=True, verbose_name=_("Телефон"))
    field_activity = models.CharField(max_length=255, verbose_name=_("Основная сфера деятельности"))
    description = models.TextField(
        max_length=255, blank=True, null=True, verbose_name=_("Описание")
    )
    is_blacklisted = models.BooleanField(
        default=False, blank=True, verbose_name=_("В черном списке")
    )
    blacklist_reason = models.TextField(
        blank=True, null=True, verbose_name=_("Причина почему в черном списке")
    )
    contact_person = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="contact_persons",
        verbose_name=_("Контактное лицо"),
    )
    category = models.CharField(
        choices=CounterPartyCategoryChoices.choices,
        max_length=20,
        blank=True,
        null=True,
        verbose_name=_("Категория контрагента"),
    )
    first_name = models.CharField(max_length=255, verbose_name=_("Имя"), blank=True, null=True)
    last_name = models.CharField(max_length=255, verbose_name=_("Фамилия"), blank=True, null=True)
    patronymic = models.CharField(max_length=255, verbose_name=_("Отчество"), blank=True, null=True)
    work = models.CharField(max_length=255, verbose_name=_("Место работы"), blank=True, null=True)
    position = models.CharField(max_length=255, verbose_name=_("Должность"), blank=True, null=True)
    main_area_activity = models.TextField(
        blank=True, null=True, verbose_name=_("Основная сфера деятельности")
    )

    class Meta:
        verbose_name = _("Контрагент")
        verbose_name_plural = _("Контрагент")
        db_table = "counter_parties"
        constraints = [
            models.UniqueConstraint(
                fields=["company", "inn"], name="unique_inn_per_company_counter_partie"
            )
        ]

    def __str__(self):
        return str(self.inn)


class CompanyNumbersModel(TimestampedModel):
    company = models.ForeignKey(
        to="companies.CompanyModel",
        on_delete=models.CASCADE,
        related_name="company_numbers",
        verbose_name=_("Компания"),
    )
    phone_number = models.CharField(max_length=255, verbose_name=_("Телефон"))

    class Meta:
        verbose_name = _("Номер компании")
        verbose_name_plural = _("Номера компаний")
        db_table = "company_numbers"
        unique_together = ("company", "phone_number")

    def __str__(self):
        return f"{self.company}: {self.phone_number}"


class CompanySettingModel(TimestampedModel):
    company = models.OneToOneField(
        to="companies.CompanyModel",
        on_delete=models.CASCADE,
        related_name="settings",
        verbose_name=_("Настройки компании"),
    )
    is_leads = models.BooleanField(default=False, verbose_name=_("Лиды"))
    is_orders = models.BooleanField(default=False, verbose_name=_("Заказы"))
    is_employees = models.BooleanField(default=False, verbose_name=_("Сотрудники"))
    is_company = models.BooleanField(default=False, verbose_name=_("Компания"))
    is_widgets = models.BooleanField(default=False, verbose_name=_("Виджеты"))
    is_counterparties = models.BooleanField(default=False, verbose_name=_("Контрагенты"))
    is_memos = models.BooleanField(default=False, verbose_name=_("Служебные записки"))
    is_tasks = models.BooleanField(default=False, verbose_name=_("Задачи"))
    is_settings = models.BooleanField(default=False, verbose_name=_("Настройки"))

    class Meta:
        verbose_name = _("Настройки компании")
        verbose_name_plural = _("Настройки компании")
        db_table = "company_settings"

    def __str__(self):
        return str(self.company)
