import logging
from typing import Any

import requests

from app import settings

logger = logging.getLogger(__name__)


class SendNotificationService:
    def send(self, chat_id: int, message: str) -> dict[str, Any]:
        url = f"{settings.TGBOT_ENDPOINT}/bot{settings.TGBOT_TOKEN}/sendMessage"
        payload = {
            "chat_id": chat_id,
            "text": message,
            "parse_mode": "MarkdownV2",
        }
        try:
            response = requests.post(url, json=payload, timeout=10)
            data = response.json()

            if not response.ok or not data.get("ok"):
                logger.error(f"Telegram API error: {data}")
                raise Exception(f"Ошибка Telegram API: {data.get('description')}")

            return data
        except requests.RequestException as e:
            logger.exception("Сетевая ошибка при отправке сообщения в Telegram")
            raise Exception(f"Ошибка отправки в Telegram: {e}")
