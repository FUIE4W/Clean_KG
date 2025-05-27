from django.db import models
from django.utils.translation import gettext_lazy as _


class MemosCurrencyChoices(models.TextChoices):
    SOM = "som", _("Сом")
    USD = "usd", _("Доллар США")


class MemosTypeOfPaymentChoices(models.TextChoices):
    cash = "cash", _("Наличные")
    ENUMERATION = "enumeration", _("Перечисление")
    E_WALLETS = "e_wallets", _("Эл.кошельки")


class MemosPaymentRegularityChoices(models.TextChoices):
    ONE_TIME = "one_time", _("Разовый")
    REGULAR = "regular", _("Регулярный")
