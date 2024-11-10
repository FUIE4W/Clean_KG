from django.db import models
from django.utils.translation import gettext_lazy as _


class SocialNetworkChoices(models.TextChoices):
    INSTAGRAM = "instagram", _("Instagram")
    FACEBOOK = "facebook", _("Facebook")
    YOU_TUBE = "youtube", _("YouTube")
    TELEGRAM = "telegram", _("Telegram")
    WHATSAPP = "whatsapp", _("Whatsapp")


class UnitChoices(models.TextChoices):
    UNIT = "unit", _("Единица")
    PIECE = "piece", _("Штука")
    M2 = "m2", _("Квадратный метр")
    KIT = "kit", _("Комплект")
