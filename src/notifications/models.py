from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils.translation import gettext_lazy as _

from app.models import TimestampedModel
from notifications.choices import NotificationStatusChoices


class NotificationModel(TimestampedModel):
    user = models.ForeignKey(
        to="users.User",
        on_delete=models.CASCADE,
        verbose_name=_("Пользователь"),
        related_name="notifications",
    )
    content = models.TextField(verbose_name=_("Содержание"))
    status = models.CharField(
        max_length=10,
        choices=NotificationStatusChoices.choices,
        default=NotificationStatusChoices.PENDING,
        verbose_name=_("Статус"),
    )

    class Meta:
        verbose_name = _("Уведомление")
        verbose_name_plural = _("Уведомления")
        db_table = "notifications"


@receiver(post_save, sender=NotificationModel)
def send_notification(sender, instance, created, **kwargs):
    from notifications.tasks import notification_task

    if created:
        notification_task.apply_async(args=(instance.id,), countdown=1)
