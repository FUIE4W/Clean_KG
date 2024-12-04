import pyotp
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models, transaction
from django.utils.translation import gettext_lazy as _
from django_resized import ResizedImageField
from semdep.parsers.poetry import poetry

from app.models import TimestampedModel
from employees.choices import EmployeeRoleChoices
from users.managers import ActivationCodeQueryset, CustomUserManager
from users.media_path import user_avatar_upload_path
from users.service import generate_random_id


class User(AbstractUser):
    email = models.EmailField(_("email address"), blank=True, null=True)
    phone = models.CharField(verbose_name=_("phone number"), max_length=255, unique=True)
    telegram = models.CharField(verbose_name=_("telegram"), max_length=255, blank=True, null=True)
    avatar = ResizedImageField(
        size=None,
        upload_to=user_avatar_upload_path,
        blank=True,
        null=True,
        verbose_name=_("Аватарка"),
    )
    objects = CustomUserManager()
    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS: list = []

    @property
    def is_owner(self):
        return self.companies.exists()

    @property
    def is_employee(self):
        return self.employees.filter(role=EmployeeRoleChoices.EMPLOYEE).exists()

    @property
    def is_executor(self):
        return self.employees.filter(role=EmployeeRoleChoices.EXECUTOR).exists()

    @property
    def company_id(self):
        company = self.companies.first()
        return company.id if company else None

    @property
    def employee_id(self):
        employee = self.employees.first()
        return employee.id if employee else None

class ActivationCode(TimestampedModel):
    """
    Model to store activation codes for User model
    """

    id_message = models.CharField(
        max_length=12,
        validators=[
            RegexValidator(
                regex=r"^[a-zA-Z0-9]{1,12}$",
                message="Id сообщения должно содержать только латинские буквы и цифры длиной до 12 знаков.",
            )
        ],
        default=generate_random_id,
    )
    code = models.CharField(max_length=255, blank=True, null=True)
    verified = models.BooleanField(verbose_name=_("Verified"), default=False)
    user = models.ForeignKey(
        User,
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
        verbose_name=_("User"),
        related_name="activation_codes",
    )
    phone = models.CharField(verbose_name=_("Phone"), max_length=255, db_index=True)
    tries = models.IntegerField(default=0, blank=False)

    objects = ActivationCodeQueryset.as_manager()

    def __str__(self):
        return str(self.code)

    @classmethod
    def generate(cls, phone, user=None):
        with transaction.atomic():
            instance = cls()
            instance.user = user
            instance.save()
            hotp = pyotp.HOTP(settings.HOTP_KEY, digits=settings.ACTIVATION_CODE_LENGTH)
            code = hotp.at(instance.pk)
            if cls.objects.active().filter(code=code).exists():
                return cls.generate(phone)

            cls.objects.active().filter(phone=phone).exclude(code=code).delete()
            instance.code = code
            instance.phone = phone
            instance.save()
            return instance


class AddressModel(TimestampedModel):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="addresses", verbose_name=_("Пользователь")
    )
    city = models.ForeignKey(
        to="directories.CityModel",
        on_delete=models.CASCADE,
        related_name="addresses",
        verbose_name=_("Город"),
    )
    address = models.CharField(max_length=255, verbose_name=_("Адрес"))
    house_number = models.PositiveIntegerField(blank=True, null=True, verbose_name=_("Номер дома"))
    number_of_apartments = models.PositiveIntegerField(
        blank=True, null=True, verbose_name=_("Номер квартиры")
    )
    entrance_number = models.PositiveIntegerField(
        blank=True, null=True, verbose_name=_("Номер подъезда")
    )
    floor = models.PositiveIntegerField(blank=True, null=True, verbose_name=_("Этаж"))
    intercom_code = models.CharField(
        max_length=255, blank=True, null=True, verbose_name=_("Код домофона")
    )
    is_default = models.BooleanField(default=False)
    additional_information = models.TextField(
        blank=True, null=True, verbose_name=_("Дополнительная информация")
    )

    class Meta:
        verbose_name = "Адрес"
        verbose_name_plural = "Адреса"
        db_table = "addresses"

    def __str__(self):
        return self.address


class AddressContactPersonModel(TimestampedModel):
    address = models.ForeignKey(
        AddressModel, on_delete=models.CASCADE, related_name="contact_persons"
    )
    first_name = models.CharField(max_length=255, verbose_name=_("Имя"))
    last_name = models.CharField(max_length=255, verbose_name=_("Фамилия"), blank=True, null=True)
    middle_name = models.CharField(
        max_length=255, blank=True, null=True, verbose_name=_("Отчество")
    )
    contact_person = models.CharField(max_length=255, verbose_name=_("Контактное лицо"))
    phone = models.CharField(max_length=255, verbose_name=_("Телефон"))

    class Meta:
        verbose_name = "Контактное лицо"
        verbose_name_plural = "Контактные лица"
        db_table = "address_contact_persons"

    def __str__(self):
        return self.contact_person


class ContactPersonModel(TimestampedModel):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="contact_persons", verbose_name=_("Пользователь")
    )
    first_name = models.CharField(max_length=255, verbose_name=_("Имя"))
    last_name = models.CharField(max_length=255, verbose_name=_("Фамилия"), blank=True, null=True)
    middle_name = models.CharField(
        max_length=255, blank=True, null=True, verbose_name=_("Отчество")
    )
    contact_person = models.CharField(max_length=255, verbose_name=_("Контактное лицо"))
    phone = models.CharField(max_length=255, verbose_name=_("Телефон"))

    class Meta:
        verbose_name = "Контактное лицо"
        verbose_name_plural = "Контактные лица"
        db_table = "contact_persons"

    def __str__(self):
        return self.contact_person
