# notifications/serializers.py
from rest_framework import serializers
from .models import Notification

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = "__all__"

    def validate_channels(self, value):
        allowed = ["email", "sms", "telegram"]
        for v in value:
            if v not in allowed:
                raise serializers.ValidationError(f"Недопустимый канал: {v}")
        return value
    
    def validate(self, data):
        channels = data.get("channels", [])
        extra_data = data.get("extra_data", {})

        if "sms" in channels and not extra_data.get("phone_number"):
            raise serializers.ValidationError(
                {"extra_data": "Для SMS нужно указать phone_number"}
            )

        if "telegram" in channels and not extra_data.get("telegram_chat_id"):
            raise serializers.ValidationError(
                {"extra_data": "Для Telegram нужно указать telegram_chat_id"}
            )

        return data
