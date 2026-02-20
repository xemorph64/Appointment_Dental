from django.db import models
from django.conf import settings


class Appointment(models.Model):
    """Core appointment model."""

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        CONFIRMED = 'confirmed', 'Confirmed'
        CHECKED_IN = 'checked_in', 'Checked In'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'
        NO_SHOW = 'no_show', 'No Show'

    class Source(models.TextChoices):
        ONLINE_SELF = 'online_self', 'Online (Self)'
        ONLINE_RECEPTIONIST = 'online_receptionist', 'Online (Receptionist)'
        PHONE = 'phone', 'Phone'
        WALK_IN = 'walk_in', 'Walk-in'

    patient = models.ForeignKey(
        'patients.Patient',
        on_delete=models.CASCADE,
        related_name='appointments',
    )
    dentist = models.ForeignKey(
        'scheduling.Dentist',
        on_delete=models.CASCADE,
        related_name='appointments',
    )
    appointment_type = models.ForeignKey(
        'clinic_config.AppointmentType',
        on_delete=models.PROTECT,
        related_name='appointments',
    )
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.CONFIRMED,
    )
    source = models.CharField(
        max_length=25,
        choices=Source.choices,
        default=Source.ONLINE_SELF,
    )
    notes = models.TextField(blank=True)
    cancellation_reason = models.TextField(blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_appointments',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'appointments'
        ordering = ['start_time']
        indexes = [
            models.Index(fields=['dentist', 'start_time']),
            models.Index(fields=['patient']),
            models.Index(fields=['status']),
            models.Index(fields=['start_time']),
        ]

    def __str__(self):
        return (
            f"{self.patient} with {self.dentist} "
            f"on {self.start_time.strftime('%Y-%m-%d %H:%M')} ({self.status})"
        )


class WaitlistEntry(models.Model):
    """Waitlist for patients wanting cancelled slot notifications."""

    class TimePref(models.TextChoices):
        MORNING = 'morning', 'Morning'
        AFTERNOON = 'afternoon', 'Afternoon'
        ANY = 'any', 'Any Time'

    class Status(models.TextChoices):
        WAITING = 'waiting', 'Waiting'
        OFFERED = 'offered', 'Slot Offered'
        ACCEPTED = 'accepted', 'Accepted'
        EXPIRED = 'expired', 'Expired'
        CANCELLED = 'cancelled', 'Cancelled'

    patient = models.ForeignKey(
        'patients.Patient',
        on_delete=models.CASCADE,
        related_name='waitlist_entries',
    )
    appointment_type = models.ForeignKey(
        'clinic_config.AppointmentType',
        on_delete=models.CASCADE,
    )
    preferred_dentist = models.ForeignKey(
        'scheduling.Dentist',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    date_range_start = models.DateField()
    date_range_end = models.DateField()
    time_preference = models.CharField(
        max_length=10,
        choices=TimePref.choices,
        default=TimePref.ANY,
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.WAITING,
    )
    notified_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'waitlist_entries'
        ordering = ['created_at']

    def __str__(self):
        return f"{self.patient} waiting for {self.appointment_type} ({self.status})"
