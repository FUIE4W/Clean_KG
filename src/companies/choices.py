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


class WorkingHoursDayChoices(models.TextChoices):
    MONDAY = "monday", _("Понедельник")
    TUESDAY = "tuesday", _("Вторник")
    WEDNESDAY = "wednesday", _("Среда")
    THURSDAY = "thursday", _("Четверг")
    FRIDAY = "friday", _("Пятница")
    SATURDAY = "saturday", _("Суббота")
    SUNDAY = "sunday", _("Воскресенье")

class CounterPartyChoices(models.TextChoices):
    LEGAL_ENTITY = "legal_entity", _("Юридическое лицо")
    INDIVIDUAL = "individual", _("Физическое лицо")

class RoleChoices(models.TextChoices):
    IS_OWNER = "is_owner", _("is owner")
    IS_EMPLOYEE = "is_employee", _("is employee")
    IS_EXECUTOR = "is_executor", _("is executor")
    IS_CLIENT = "is_client", _("is client")
