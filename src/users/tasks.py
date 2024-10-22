from celery import Task
from app.celery import app as celery_app

from users.models import User, ActivationCode
from users.service import NikitaSmsService


class SendPhoneActivationCodeTask(Task):
    def run(self, user_id: int, *args, **kwargs) -> None:
        user = User.objects.get(id=user_id)
        code = ActivationCode.generate(phone=user.phone, user=user)
        text = f"Ваш код для входа в систему: {code.code}"
        NikitaSmsService().send_sms(id_message=code.id_message, text=text, phone=code.phone)


send_phone_activation_code_task = celery_app.register_task(SendPhoneActivationCodeTask())
