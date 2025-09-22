from celery import shared_task
from .models import Notification
from .services.email_service import send_email
from .services.sms_service import send_sms
from .services.telegram_service import send_telegram


@shared_task
def send_notification_task(notification_id):
    try:
        notif = Notification.objects.get(id=notification_id)
    except Notification.DoesNotExist:
        return

    user = notif.user
    extra = notif.extra_data or {}

    success = False
    delivered_channels = []

    for channel in notif.channels:
        try:
            if channel == "email":
                send_email(user.email, notif.text)
            elif channel == "sms":
                phone = extra.get("phone_number")
                if not phone:
                    raise ValueError("Не указан номер телефона в extra_data")
                send_sms(phone, notif.text)
            elif channel == "telegram":
                chat_id = extra.get("telegram_chat_id")
                if not chat_id:
                    raise ValueError("Не указан telegram_chat_id в extra_data")
                send_telegram(chat_id, notif.text)

            delivered_channels.append(channel)
            success = True
            break
        except Exception as e:
            print(f"Ошибка {channel}: {e}")
            continue

    if success and len(delivered_channels) == len(notif.channels):
        notif.status = "sent"
    elif success:
        notif.status = "partially_sent"
    else:
        notif.status = "failed"

    notif.save()