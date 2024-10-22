import pyotp
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models, transaction
from django.utils.translation import gettext_lazy as _

from app.models import TimestampedModel
from users.managers import ActivationCodeQueryset, CustomUserManager
from users.media_path import user_avatar_upload_path
from users.service import generate_random_id


class User(AbstractUser):
    email = models.EmailField(_("email address"), blank=True, null=True)
    phone = models.CharField(verbose_name=_("phone number"), max_length=255, unique=True)
    telegram = models.CharField(verbose_name=_("telegram"), max_length=255, blank=True, null=True)
    avatar = models.ImageField(
        upload_to=user_avatar_upload_path, blank=True, null=True, verbose_name=_("Аватарка")
    )
    objects = CustomUserManager()

    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS: list = []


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
