from django.db import models
from django.utils.translation import gettext_lazy as _


class ReservationStateChoices(models.TextChoices):
    SERVICE = "service", _("Service")
    CONTACT = "contact", _("Contact")
    ADDRESS = "address", _("Address")
    PAYMENT = "payment", _("Payment")
    ADDITIONALLY = "additionally", _("Additionally")


class ReservationStatusChoices(models.TextChoices):
    DRAFT = "draft", _("Черновик")
    NEW_APPEAL = "new_appeal", _("Новое обращение")
    IN_PROCESSING = "in_processing", _("В обработке")
    TRANSFERRED_TO_ORDER = "transferred_to_order", _("Переданы в заказ")
    CLOSED_UNSUCCESSFULLY = "closed_unsuccessfully", _("Закрыт неуспешно")


class ReservationRegularityChoices(models.TextChoices):
    ONE_TIME_CLEANING = "one_time_cleaning", _("Одноразовая уборка")
    WEEKLY_CLEANING = "weekly_cleaning", _("Еженедельная уборка")
    EVERY_TWO_WEEKS = "every_two_weeks", _("Каждые 2 недели")
    EVERY_THREE_WEEKS = "every_three_weeks", _("Каждые 3 недели")
    EVERY_FOUR_WEEKS = "every_four_weeks", _("Каждые 4 недели")
    EVERY_SIX_WEEKS = "every_six_weeks", _("Каждые 6 недели")
    EVERY_EIGHT_WEEKS = "every_eight_weeks", _("Каждые 8 недели")


class ReservationPaymentMethodChoices(models.TextChoices):
    IN_CASH = "in_cash", _("Наличными")
    BANK_CARD = "bank_card", _("Банковской картой")
