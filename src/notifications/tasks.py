import logging

from celery import Task
from app.celery import app as celery_app
from notifications.choices import NotificationStatusChoices
from notifications.models import NotificationModel
from notifications.service import SendNotificationService

logger = logging.getLogger(__name__)


class NotificationTask(Task):
    name = "send_notification"

    def run(self, notification_id, *args, **kwargs):
        try:
            notification = NotificationModel.objects.get(id=notification_id)

            if not notification.user.chat_id:
                logger.warning(f"Пользователь {notification.user_id} не имеет chat_id")
                return

            service = SendNotificationService()
            result = service.send(
                chat_id=int(notification.user.chat_id),
                message=notification.content
            )

            if result.get("ok"):
                notification.status = NotificationStatusChoices.SENT
                logger.info(f"Уведомление {notification_id} успешно отправлено")
            else:
                logger.error(f"Ошибка при отправке уведомления {notification_id}: {result}")
                notification.status = NotificationStatusChoices.PENDING

            notification.save()

        except NotificationModel.DoesNotExist:
            logger.error(f"Уведомление с id {notification_id} не найдено")
        except Exception as e:
            logger.exception(f"Ошибка в задаче отправки уведомления {notification_id}: {e}")


notification_task = celery_app.register_task(NotificationTask())
