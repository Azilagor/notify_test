import requests
from django.conf import settings


def send_sms(phone_number: str, text: str):
    if not phone_number:
        raise ValueError("Номер телефона не указан")

    url = "https://smsc.ru/sys/send.php"
    payload = {
        "login": settings.SMSC_LOGIN,
        "psw": settings.SMSC_PASSWORD,
        "phones": phone_number,
        "mes": text,
        "sender": getattr(settings, "SMSC_SENDER", ""),
        "fmt": 3
    }

    resp = requests.get(url, params=payload)
    data = resp.json()

    if "error" in data:
        raise Exception(f"SMSC error: {data['error']}")
    return data
