from django.db import models
from django.conf import settings


class Dentist(models.Model):
    """Dentist profile linked to a User account."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='dentist_profile',
    )
    specializations = models.JSONField(
        default=list,
        blank=True,
        help_text='List of specializations, e.g. ["Endodontics", "Orthodontics"]',
    )
    license_number = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'dentists'

    def __str__(self):
        return f"Dr. {self.user.get_full_name() or self.user.username}"


class DentistSchedule(models.Model):
    """Recurring weekly schedule template for a dentist."""

    class DayOfWeek(models.IntegerChoices):
        MONDAY = 0, 'Monday'
        TUESDAY = 1, 'Tuesday'
        WEDNESDAY = 2, 'Wednesday'
        THURSDAY = 3, 'Thursday'
        FRIDAY = 4, 'Friday'
        SATURDAY = 5, 'Saturday'
        SUNDAY = 6, 'Sunday'

    dentist = models.ForeignKey(
        Dentist,
        on_delete=models.CASCADE,
        related_name='schedules',
    )
    day_of_week = models.IntegerField(choices=DayOfWeek.choices)
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'dentist_schedules'
        unique_together = ['dentist', 'day_of_week']
        ordering = ['day_of_week', 'start_time']

    def __str__(self):
        return (
            f"{self.dentist} - {self.get_day_of_week_display()} "
            f"{self.start_time.strftime('%H:%M')}-{self.end_time.strftime('%H:%M')}"
        )


class ScheduleOverride(models.Model):
    """Date-specific schedule changes (day off, modified hours, extra day)."""

    dentist = models.ForeignKey(
        Dentist,
        on_delete=models.CASCADE,
        related_name='schedule_overrides',
    )
    date = models.DateField()
    is_available = models.BooleanField(
        default=False,
        help_text='False = day off, True = working (use start/end times)',
    )
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    reason = models.CharField(max_length=200, blank=True)

    class Meta:
        db_table = 'schedule_overrides'
        unique_together = ['dentist', 'date']
        ordering = ['date']

    def __str__(self):
        status = 'Working' if self.is_available else 'Off'
        return f"{self.dentist} - {self.date} ({status})"
