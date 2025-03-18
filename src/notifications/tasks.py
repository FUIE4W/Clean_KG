from celery import Task
from app.celery import app as celery_app
from notifications.choices import NotificationStatusChoices
from notifications.models import NotificationModel
from notifications.service import SendNotificationService


class NotificationTask(Task):
    def run(self, notification_id,*args, **kwargs):
        notification = NotificationModel.objects.get(id=notification_id)
        if notification.status == NotificationStatusChoices.SENT:
            return
        service = SendNotificationService()
        result = service.send(chat_id=notification.user.chat_id, message=notification.content)

        if result.get('status_code') == 200:
            notification.status = NotificationStatusChoices.SENT
            notification.save()
        else:
            notification.status = NotificationStatusChoices.PENDING
            notification.save()

notification_task = celery_app.register_task(NotificationTask())