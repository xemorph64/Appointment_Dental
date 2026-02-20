from django.db import models


class ClinicSettings(models.Model):
    """Singleton model for clinic-wide configuration."""

    clinic_name = models.CharField(max_length=200, default='Dental Clinic')
    address = models.TextField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    timezone = models.CharField(max_length=50, default='UTC')
    slot_granularity_minutes = models.PositiveIntegerField(
        default=15,
        help_text='Minimum scheduling increment in minutes',
    )
    max_advance_booking_days = models.PositiveIntegerField(
        default=90,
        help_text='How far in advance patients can book',
    )
    cancellation_window_hours = models.PositiveIntegerField(
        default=24,
        help_text='Free cancellation deadline (hours before appointment)',
    )
    no_show_threshold = models.PositiveIntegerField(
        default=3,
        help_text='Number of no-shows before patient is flagged',
    )

    class Meta:
        db_table = 'clinic_settings'
        verbose_name = 'Clinic Settings'
        verbose_name_plural = 'Clinic Settings'

    def __str__(self):
        return self.clinic_name

    def save(self, *args, **kwargs):
        # Enforce singleton
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_settings(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class AppointmentType(models.Model):
    """Types of dental appointments with duration and buffer config."""

    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    duration_minutes = models.PositiveIntegerField(
        help_text='Standard duration in minutes',
    )
    buffer_minutes = models.PositiveIntegerField(
        default=10,
        help_text='Buffer time after appointment for cleanup/sterilization',
    )
    color = models.CharField(
        max_length=7,
        default='#4A90D9',
        help_text='Hex color for calendar display',
    )
    requires_specialist = models.BooleanField(
        default=False,
        help_text='If true, only specialist dentists can perform this',
    )
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'appointment_types'
        ordering = ['sort_order', 'name']

    def __str__(self):
        return f"{self.name} ({self.duration_minutes}min)"

    @property
    def total_duration(self):
        return self.duration_minutes + self.buffer_minutes


class Holiday(models.Model):
    """Clinic holidays / closures."""

    date = models.DateField()
    name = models.CharField(max_length=200)
    is_full_day = models.BooleanField(default=True)
    dentist = models.ForeignKey(
        'scheduling.Dentist',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='If null, applies to entire clinic',
    )

    class Meta:
        db_table = 'holidays'
        ordering = ['date']
        unique_together = ['date', 'dentist']

    def __str__(self):
        scope = self.dentist or 'All'
        return f"{self.name} - {self.date} ({scope})"
