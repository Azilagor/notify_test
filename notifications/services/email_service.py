from django.core.mail import send_mail
from django.conf import settings


def send_email(to_email: str, text: str):
    if not to_email:
        raise ValueError("Email пользователя не указан")

    send_mail(
        subject="Уведомление",
        message=text,
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[to_email],
        fail_silently=False,
    )
