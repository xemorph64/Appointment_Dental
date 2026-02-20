"""
Availability Service — computes open time slots on-the-fly.

This is the core scheduling engine. Slots are NOT stored as rows — they're
computed from:
  1. DentistSchedule (recurring weekly template)
  2. ScheduleOverride (date-specific changes)
  3. Holiday (clinic/dentist closures)
  4. Existing Appointments (already booked slots)
"""

from datetime import datetime, date, time, timedelta
from typing import Optional
from django.utils import timezone
from .models import Dentist, DentistSchedule, ScheduleOverride
from appointments.models import Appointment
from clinic_config.models import AppointmentType, Holiday, ClinicSettings


class AvailabilityService:

    def get_available_slots(
        self,
        target_date: date,
        appointment_type_id: int,
        dentist_id: Optional[int] = None,
    ) -> list[dict]:
        """
        Get available time slots for a specific date and appointment type.

        Returns a list of dicts:
        [
            {
                "dentist_id": 1,
                "dentist_name": "Dr. Smith",
                "start_time": "2026-02-20T09:00:00",
                "end_time": "2026-02-20T09:30:00",
            },
            ...
        ]
        """
        try:
            appt_type = AppointmentType.objects.get(
                id=appointment_type_id, is_active=True
            )
        except AppointmentType.DoesNotExist:
            return []

        settings = ClinicSettings.get_settings()

        # Don't allow booking in the past
        today = timezone.now().date()
        if target_date < today:
            return []

        # Don't allow booking too far in advance
        max_date = today + timedelta(days=settings.max_advance_booking_days)
        if target_date > max_date:
            return []

        # Get dentists to check
        if dentist_id:
            dentists = Dentist.objects.filter(id=dentist_id, is_active=True)
        else:
            dentists = Dentist.objects.filter(is_active=True)

        # If specialist required, filter dentists
        if appt_type.requires_specialist:
            # Filter dentists who have matching specialization
            filtered = []
            for d in dentists:
                if isinstance(d.specializations, list) and any(
                    spec.lower() in appt_type.name.lower()
                    for spec in d.specializations
                ):
                    filtered.append(d)
            if not filtered:
                filtered = list(dentists)  # Fallback: show all if none match
            dentists = filtered

        # Check for clinic-wide holiday
        clinic_holiday = Holiday.objects.filter(
            date=target_date, dentist__isnull=True, is_full_day=True
        ).exists()
        if clinic_holiday:
            return []

        all_slots = []
        for dentist in dentists:
            slots = self._get_dentist_slots(
                dentist=dentist,
                target_date=target_date,
                duration=appt_type.duration_minutes,
                buffer=appt_type.buffer_minutes,
                granularity=settings.slot_granularity_minutes,
            )
            for slot_start, slot_end in slots:
                all_slots.append({
                    'dentist_id': dentist.id,
                    'dentist_name': str(dentist),
                    'start_time': slot_start.isoformat(),
                    'end_time': slot_end.isoformat(),
                })

        return all_slots

    def get_available_dates(
        self,
        start_date: date,
        end_date: date,
        appointment_type_id: int,
        dentist_id: Optional[int] = None,
    ) -> list[str]:
        """Get list of dates that have at least one available slot."""
        available = []
        current = start_date
        while current <= end_date:
            slots = self.get_available_slots(current, appointment_type_id, dentist_id)
            if slots:
                available.append(current.isoformat())
            current += timedelta(days=1)
        return available

    def _get_dentist_slots(
        self,
        dentist: Dentist,
        target_date: date,
        duration: int,
        buffer: int,
        granularity: int,
    ) -> list[tuple[datetime, datetime]]:
        """Compute available slots for a single dentist on a single date."""

        # Check dentist-specific holiday
        if Holiday.objects.filter(
            date=target_date, dentist=dentist, is_full_day=True
        ).exists():
            return []

        # Get working hours for this date
        working_hours = self._get_working_hours(dentist, target_date)
        if not working_hours:
            return []

        work_start, work_end = working_hours

        # Build datetime objects
        day_start = timezone.make_aware(
            datetime.combine(target_date, work_start)
        )
        day_end = timezone.make_aware(
            datetime.combine(target_date, work_end)
        )

        # Get existing appointments for this dentist on this date
        existing = Appointment.objects.filter(
            dentist=dentist,
            start_time__date=target_date,
        ).exclude(
            status__in=[Appointment.Status.CANCELLED, Appointment.Status.NO_SHOW]
        ).order_by('start_time').values_list('start_time', 'end_time')

        # Build list of busy periods (including buffer after each)
        busy_periods = []
        for appt_start, appt_end in existing:
            # Add buffer after the appointment
            busy_end = appt_end + timedelta(minutes=buffer)
            busy_periods.append((appt_start, busy_end))

        # If today, don't show slots that have already passed
        now = timezone.now()
        if target_date == now.date():
            # Round up to next granularity increment
            minutes_past = now.minute % granularity
            if minutes_past > 0:
                adjusted = now + timedelta(minutes=granularity - minutes_past)
            else:
                adjusted = now
            adjusted = adjusted.replace(second=0, microsecond=0)
            if adjusted > day_start:
                day_start = adjusted

        # Generate candidate slots
        total_needed = duration + buffer
        slots = []
        current = day_start

        while current + timedelta(minutes=duration) <= day_end:
            slot_end = current + timedelta(minutes=duration)

            # Check if this slot overlaps with any busy period
            is_available = True
            for busy_start, busy_end in busy_periods:
                if current < busy_end and slot_end > busy_start:
                    is_available = False
                    # Jump to end of busy period
                    current = busy_end
                    # Round up to next granularity
                    minutes_past = current.minute % granularity
                    if minutes_past > 0:
                        current = current + timedelta(minutes=granularity - minutes_past)
                    current = current.replace(second=0, microsecond=0)
                    break

            if is_available:
                slots.append((current, slot_end))
                current += timedelta(minutes=granularity)

        return slots

    def _get_working_hours(
        self,
        dentist: Dentist,
        target_date: date,
    ) -> Optional[tuple[time, time]]:
        """
        Get working hours for a dentist on a specific date.
        Override takes priority over recurring schedule.
        """
        # Check for override first
        try:
            override = ScheduleOverride.objects.get(
                dentist=dentist, date=target_date
            )
            if not override.is_available:
                return None  # Day off
            return (override.start_time, override.end_time)
        except ScheduleOverride.DoesNotExist:
            pass

        # Fall back to recurring schedule
        day_of_week = target_date.weekday()  # Monday=0, Sunday=6
        try:
            schedule = DentistSchedule.objects.get(
                dentist=dentist, day_of_week=day_of_week, is_active=True
            )
            return (schedule.start_time, schedule.end_time)
        except DentistSchedule.DoesNotExist:
            return None  # Not scheduled to work this day

    def is_slot_available(
        self,
        dentist_id: int,
        start_time: datetime,
        end_time: datetime,
    ) -> bool:
        """Check if a specific slot is still available."""
        # Check for conflicting appointments
        conflicting = Appointment.objects.filter(
            dentist_id=dentist_id,
            start_time__lt=end_time,
            end_time__gt=start_time,
        ).exclude(
            status__in=[Appointment.Status.CANCELLED, Appointment.Status.NO_SHOW]
        ).exists()

        if conflicting:
            return False

        # Verify dentist is working at this time
        dentist = Dentist.objects.get(id=dentist_id)
        working_hours = self._get_working_hours(dentist, start_time.date())
        if not working_hours:
            return False

        work_start = timezone.make_aware(
            datetime.combine(start_time.date(), working_hours[0])
        )
        work_end = timezone.make_aware(
            datetime.combine(start_time.date(), working_hours[1])
        )

        return start_time >= work_start and end_time <= work_end
