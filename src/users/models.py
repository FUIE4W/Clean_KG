from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

from users.managers import CustomUserManager
from users.media_path import user_avatar_upload_path


class User(AbstractUser):
    email = models.EmailField(_("email address"), blank=True, null=True)
    phone = models.CharField(verbose_name=_("phone number"), max_length=255, unique=True)
    telegram = models.CharField(verbose_name=_("telegram"), max_length=255, blank=True, null=True)
    avatar = models.ImageField(upload_to=user_avatar_upload_path, blank=True, null=True, verbose_name=_('Аватарка'))
    objects = CustomUserManager()

    USERNAME_FIELD = 'phone'
    REQUIRED_FIELDS = []
