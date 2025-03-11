import random
import string
from typing import Any
import requests
from django.conf import settings
from django.template.loader import render_to_string

from users.exceptions import NikitaBadResponseException


class NikitaSmsService:
    template_name = "nikita/sms.xml"

    def send_sms(self, id_message: str, text: str, phone: str) -> str:
        context = {
            "login": settings.NIKITA_LOGIN,
            "password": settings.NIKITA_PASSWORD,
            "id": id_message,
            "sender": settings.NIKITA_SENDER,
            "text": text,
            "phone": phone,
        }

        rendered = render_to_string(template_name=self.template_name, context=context)

        response = requests.post(
            settings.NIKITA_URL,
            data=rendered.encode("utf-8"),
            headers={"Content-Type": "application/xml"},
        )

        if response.status_code == 200:
            print(response.text)
            return response.text
        raise NikitaBadResponseException()


def generate_random_id(length=12):
    return "".join(random.choices(string.ascii_letters + string.digits, k=length))





class SendNotificationService:
    def send(self, chat_id: int, message: str) -> dict[str, Any]:
        smessage = """
        Обращение №002-032

        *Название компании*

        *Клиент*
        - Имя: _Имя клиента_
        - Телефон: _Телефон клиента_

        *Адрес*
        - _Адрес_

        *Контактное лицо*   
        - Имя: _Имя контактного лица_
        - Телефон: _Телефон контактного лица_

        *Тип объекта*
        _Услуга - наименование услуги_

        *Объем работы*
        _Объем работы_
        """
        try:
            url = f"{settings.TGBOT_ENDPOINT}/bot{settings.TGBOT_TOKEN}/sendMessage?chat_id={chat_id}&text={smessage}&parse_mode=Markdown"
            requests.get(url)
        except Exception as e:
            raise Exception(f"Не получилось отправить сообщение {e}")
