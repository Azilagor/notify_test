from rest_framework import viewsets,status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Notification
from .serializers import NotificationSerializer
from .tasks import send_notification_task


class NotificationViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.all().order_by("-created_at")
    serializer_class = NotificationSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        notification = serializer.save()

        # Celery таск
        send_notification_task.delay(notification.id)

        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"])
    def status(self, request, pk=None):
        notif = self.get_object()
        return Response({"id": notif.id, "status": notif.status, "channels": notif.channels})

    @action(detail=True, methods=["post"])
    def retry(self, request, pk=None):
        notif = self.get_object()
        notif.status = "pending"
        notif.save()
        send_notification_task.delay(notif.id)
        return Response({"detail": "Задача отправки запущена"}, status=status.HTTP_200_OK)

    @action(detail=False, methods=["post"])
    def bulk(self, request):
        users = request.data.get("users", [])
        text = request.data.get("text")
        channels = request.data.get("channels", [])

        created = []
        for user_id in users:
            serializer = self.get_serializer(data={"user": user_id, "text": text, "channels": channels})
            serializer.is_valid(raise_exception=True)
            notif = serializer.save()
            send_notification_task.delay(notif.id)
            created.append(notif.id)

        return Response({"created_notifications": created}, status=status.HTTP_201_CREATED)