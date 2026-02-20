from rest_framework import generics
from .models import NotificationLog
from .serializers import NotificationLogSerializer
from accounts.permissions import IsStaff, IsAdminOrReceptionist


class NotificationLogListView(generics.ListAPIView):
    """Staff: view notification history."""
    serializer_class = NotificationLogSerializer
    permission_classes = [IsAdminOrReceptionist]
    filterset_fields = ['notification_type', 'channel', 'status']

    def get_queryset(self):
        qs = NotificationLog.objects.select_related('patient', 'appointment')
        appointment_id = self.request.query_params.get('appointment_id')
        if appointment_id:
            qs = qs.filter(appointment_id=appointment_id)
        patient_id = self.request.query_params.get('patient_id')
        if patient_id:
            qs = qs.filter(patient_id=patient_id)
        return qs


class FailedNotificationsView(generics.ListAPIView):
    """Receptionist dashboard: notifications that failed delivery."""
    serializer_class = NotificationLogSerializer
    permission_classes = [IsAdminOrReceptionist]
    pagination_class = None

    def get_queryset(self):
        return NotificationLog.objects.filter(
            status=NotificationLog.DeliveryStatus.FAILED
        ).select_related('patient', 'appointment').order_by('-created_at')[:50]
