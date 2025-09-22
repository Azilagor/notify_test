import requests
from django.conf import settings


def send_telegram(chat_id: str, text: str):
    if not chat_id:
        raise ValueError("Telegram chat_id не указан")

    token = getattr(settings, "TELEGRAM_BOT_TOKEN", None)
    if not token:
        raise ValueError("TELEGRAM_BOT_TOKEN не настроен в settings.py")

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": text}
    resp = requests.post(url, json=payload)

    if resp.status_code != 200:
        raise Exception(f"Ошибка отправки Telegram: {resp.text}")
