from rest_framework import serializers
from .models import NotificationLog


class NotificationLogSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)

    class Meta:
        model = NotificationLog
        fields = (
            'id', 'appointment', 'patient', 'patient_name',
            'channel', 'notification_type', 'status',
            'message', 'error_details', 'sent_at', 'created_at',
        )
        read_only_fields = fields
