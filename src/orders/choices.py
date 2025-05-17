from django.db import models
from django.utils.translation import gettext_lazy as _


class OrderStatusChoices(models.TextChoices):
    IN_PROCESSING = "in_processing", _("В работе")
    TRANSFERRED_BRIGADE = "transferred_brigade", _("Передан бригаде")
    EXECUTION = "execution", _("На исполнение")
    COMPLETED = "completed", _("Завершен")
    SUCCESSFULLY_COMPLETED = "successfully_completed", _("Успешно завершен")
    CLOSED_UNSUCCESSFULLY = "closed_unsuccessfully", _("Закрыт неуспешно")
