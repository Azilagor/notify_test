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

    success_channels = []
    failed_channels = []

    for channel in notif.channels:
        try:
            if channel == "email":
                if not user.email:
                    raise ValueError("У пользователя нет email")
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

            # если успешно
            success_channels.append(channel)

        except Exception as e:
            print(f"Ошибка при отправке через {channel}: {e}")
            failed_channels.append(channel)
            continue

    if success_channels:
        if len(success_channels) == len(notif.channels):
            notif.status = "sent"
        else:
            notif.status = "partially_sent"
    else:
        notif.status = "failed"

    notif.save()
    print(f"Notification {notif.id}: {notif.status} "
          f"(успешно: {success_channels}, ошибки: {failed_channels})")
