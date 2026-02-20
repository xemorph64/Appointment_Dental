from django.db import models
from django.conf import settings


class NotificationLog(models.Model):
    """Append-only log of all notifications sent."""

    class Channel(models.TextChoices):
        SMS = 'sms', 'SMS'
        EMAIL = 'email', 'Email'

    class NotificationType(models.TextChoices):
        CONFIRMATION = 'confirmation', 'Booking Confirmation'
        REMINDER_48H = 'reminder_48h', '48-Hour Reminder'
        REMINDER_2H = 'reminder_2h', '2-Hour Reminder'
        CANCELLATION = 'cancellation', 'Cancellation Notice'
        RESCHEDULE = 'reschedule', 'Reschedule Notice'
        WAITLIST_OFFER = 'waitlist_offer', 'Waitlist Slot Offer'

    class DeliveryStatus(models.TextChoices):
        PENDING = 'pending', 'Pending'
        SENT = 'sent', 'Sent'
        DELIVERED = 'delivered', 'Delivered'
        FAILED = 'failed', 'Failed'
        BOUNCED = 'bounced', 'Bounced'

    appointment = models.ForeignKey(
        'appointments.Appointment',
        on_delete=models.CASCADE,
        related_name='notifications',
        null=True,
        blank=True,
    )
    patient = models.ForeignKey(
        'patients.Patient',
        on_delete=models.CASCADE,
        related_name='notifications',
    )
    channel = models.CharField(max_length=5, choices=Channel.choices)
    notification_type = models.CharField(
        max_length=20,
        choices=NotificationType.choices,
    )
    status = models.CharField(
        max_length=10,
        choices=DeliveryStatus.choices,
        default=DeliveryStatus.PENDING,
    )
    message = models.TextField(blank=True)
    provider_message_id = models.CharField(max_length=200, blank=True)
    error_details = models.TextField(blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notification_logs'
        ordering = ['-created_at']

    def __str__(self):
        return (
            f"{self.notification_type} via {self.channel} "
            f"to {self.patient} ({self.status})"
        )


class AuditLog(models.Model):
    """Track all data modifications for security and debugging."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    action = models.CharField(max_length=50)
    entity_type = models.CharField(max_length=50)
    entity_id = models.PositiveBigIntegerField()
    old_value = models.JSONField(null=True, blank=True)
    new_value = models.JSONField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'audit_logs'
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.action} on {self.entity_type}#{self.entity_id} by {self.user}"
