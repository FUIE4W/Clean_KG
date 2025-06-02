from django.db import models
from django.utils.translation import gettext_lazy as _
from django_resized import ResizedImageField

from app.models import TimestampedModel
from employees.choices import EmployeeRoleChoices
from employees.media_path import employee_avatar_upload_path


class EmployeeModel(TimestampedModel):
    user = models.ForeignKey(
        to="users.User",
        on_delete=models.CASCADE,
        verbose_name=_("Пользователь"),
        related_name="employees",
    )
    company = models.ForeignKey(
        to="companies.CompanyModel",
        on_delete=models.CASCADE,
        verbose_name=_("Компания"),
        related_name="employees",
    )
    first_name = models.CharField(max_length=255, verbose_name=_("Имя"))
    last_name = models.CharField(max_length=255, verbose_name=_("Фамилия"), blank=True, null=True)
    patronymic = models.CharField(max_length=255, verbose_name=_("Отчество"), blank=True, null=True)
    inn = models.CharField(max_length=14, verbose_name=_("ИНН"))
    email = models.EmailField(unique=True, verbose_name=_("Email"), null=True, blank=True)
    phone = models.CharField(max_length=20, verbose_name=_("Телефон"))
    address = models.TextField(verbose_name=_("Адрес проживания"))
    position = models.CharField(max_length=255, verbose_name=_("Должность"))
    telegram = models.CharField(
        max_length=255, verbose_name=_("Telegram"), blank=True, null=True, unique=True
    )
    role = models.CharField(
        max_length=50, choices=EmployeeRoleChoices.choices, verbose_name=_("Роль")
    )
    work_experience = models.PositiveIntegerField(verbose_name=_("Опыт работы"), default=0)
    start_of_work = models.DateField(verbose_name=_("Дата начала работы"))
    avatar = ResizedImageField(
        size=None,
        upload_to=employee_avatar_upload_path,
        blank=True,
        null=True,
        verbose_name=_("Аватарка"),
    )
    is_blacklist = models.BooleanField(default=False, verbose_name=_("В черном списке"))
    is_active = models.BooleanField(default=True, verbose_name=_("Активный"))
    blacklist_reason = models.TextField(
        blank=True, null=True, verbose_name=_("Причина почему в черном списке")
    )
    is_top = models.BooleanField(default=False, verbose_name=_("Топ сотрудник"))

    class Meta:
        verbose_name = _("Сотрудник")
        verbose_name_plural = _("Сотрудники")
        db_table = "employees"
        unique_together = ("user", "company")
        constraints = [
            models.UniqueConstraint(fields=["company", "inn"], name="unique_inn_per_company")
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"
