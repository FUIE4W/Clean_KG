from django.db import models
from django.utils.translation import gettext_lazy as _


class NotificationStatusChoices(models.TextChoices):
    PENDING = "pending", _("Ожидает")
    SENT = "sent", _("Отправлено")
    READ = "read", _("Прочитано")
