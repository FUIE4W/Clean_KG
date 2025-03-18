from typing import Any
import requests
from semgrep.env import url
from app import settings


class SendNotificationService:
    def send(self, chat_id: int, message: str) -> dict[str, Any]:
        url = f"{settings.TGBOT_ENDPOINT}/bot{settings.TGBOT_TOKEN}/sendMessage"
        data = {
            "chat_id": chat_id,
            "text": message,
            "parse_mode": "Markdown",
        }
        try:
            response = requests.post(url, json=data)
            return response.json()
        except Exception as e:
            raise Exception(f"Не получилось отправить сообщение: {e}")
