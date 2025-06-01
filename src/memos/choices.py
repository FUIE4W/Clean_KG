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


class MemosStatusChoices(models.TextChoices):
    CREATED = "created", _("Создан")
    AGREEMENT = "agreement", _("Согласование")
    REJECTED = "rejected", _("Отклонен")
    TRANSFERRED_PAYMENT = "transferred_payment", _("Передан на оплату")
    PAID = "paid", _("Оплачено")
    WAITING_DOCUMENTS = "waiting_documents", _("Ожидание документов")
    COMPLETED = "completed", _("Исполнен")


class MemoAgreementStageChoices(models.TextChoices):
    CREATED = "created", _("Создан")
    FAMILIARIZATION = "familiarization", _("Ознакомление")
    AGREEMENT = "agreement", _("Согласование")
    PAYMENT_CONFIRMATION = "payment_confirmation", _("Подтверждение оплаты")
    WAITING_DOCUMENTS = "waiting_documents", _("Ожидание документов")


class MemoAgreementDecisionChoices(models.TextChoices):
    FAMILIARIZATION = "familiarization", _("Ознакомление")
    SUBMIT_PAYMENT = "submit_payment", _("Передать на оплату")
    CONFIRM_PAYMENT = "confirm_payment", _("Подтвердить оплату")
    GET_DOCUMENTS = "get_documents", _("Получить документы")
    REJECT = "reject", _("Отклонить")
