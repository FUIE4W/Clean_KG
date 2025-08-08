import pyotp
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models, transaction
from django.utils.translation import gettext_lazy as _
from django_resized import ResizedImageField

from app.models import TimestampedModel
from users.choices import RoleChoices
from users.managers import ActivationCodeQueryset, CustomUserManager
from users.media_path import user_avatar_upload_path
from users.service import generate_random_id


class User(AbstractUser):
    email = models.EmailField(_("email address"), blank=True, null=True)
    phone = models.CharField(verbose_name=_("phone number"), max_length=255, unique=True)
    whatsapp = models.CharField(verbose_name=_("whatsapp"), max_length=255, blank=True, null=True)
    telegram = models.CharField(
        verbose_name=_("telegram"), max_length=255, blank=True, null=True, unique=True
    )
    chat_id = models.CharField(verbose_name=_("chat id"), max_length=500, blank=True, null=True)
    avatar = ResizedImageField(
        size=None,
        upload_to=user_avatar_upload_path,
        blank=True,
        null=True,
        verbose_name=_("Аватарка"),
    )
    role = models.CharField(
        max_length=255,
        choices=RoleChoices.choices,
        verbose_name=_("роль"),
        default=RoleChoices.IS_CLIENT,
    )
    patronymic = models.CharField(verbose_name=_("Отчество"), max_length=255, blank=True, null=True)
    inn = models.CharField(max_length=14, verbose_name=_("ИНН"), blank=True, null=True)
    date_of_birth = models.DateField(verbose_name=_("Дата рождения"), blank=True, null=True)

    objects = CustomUserManager()
    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS: list = []

    @property
    def company_id(self):
        company = self.companies.first()
        return company.id if company else None

    @property
    def employee_id(self):
        employee = self.employees.first()
        return employee.id if employee else None

    @property
    def employee_company_id(self):
        employee = self.employees.first()
        return employee.company_id if employee and hasattr(employee, "company_id") else None

    @property
    def company_name(self):
        company = self.companies.first()
        return company.name if company else "У вас нет компании"

    @property
    def employee_first_name(self):
        employee = self.employees.first()
        return employee.first_name if employee else None

    @property
    def is_whatsapp(self):
        return True if self.whatsapp else False

    def __str__(self):
        return f"{self.phone} {self.first_name} {self.last_name}"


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
    house_number = models.CharField(
        max_length=20, blank=True, null=True, verbose_name=_("Номер дома")
    )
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

    @property
    def full_address(self):
        return ", ".join(
            filter(
                None,
                [
                    f"Город {self.city}" if self.city else None,
                    f"Улица {self.address}" if self.address else None,
                    f"Номер дома {self.house_number}" if self.house_number else None,
                    (
                        f"Номер квартиры {self.number_of_apartments}"
                        if self.number_of_apartments
                        else None
                    ),
                    f"Номер подъезда {self.entrance_number}" if self.entrance_number else None,
                    f"Этаж {self.floor}" if self.floor else None,
                    f"Код домофона {self.intercom_code}" if self.intercom_code else None,
                ],
            )
        )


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
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="contact_persons",
        verbose_name=_("Пользователь"),
    )
    address = models.ForeignKey(
        AddressModel,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name=_("Адрес"),
        related_name="address_contact_persons",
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

    def get_full_name(self):
        return (
            f"{self.first_name} {self.last_name or ''} {self.middle_name or ''}".strip()
            if self.first_name
            else None
        )
