"""
Booking Service — handles appointment creation with race condition prevention.

Two-layer strategy:
  1. Application-level validation (check availability)
  2. Database-level safety (unique constraint catches concurrent conflicts)
"""

from datetime import timedelta
from django.utils import timezone
from django.db import IntegrityError, transaction
from .models import Appointment
from patients.models import Patient
from scheduling.models import Dentist
from scheduling.services import AvailabilityService
from clinic_config.models import AppointmentType


class BookingService:

    def __init__(self):
        self.availability = AvailabilityService()

    def create_guest_booking(self, data: dict) -> Appointment:
        """Create booking for unauthenticated (guest) patient."""

        # Get or create patient by phone/email
        patient, created = Patient.objects.get_or_create(
            phone=data['phone'],
            defaults={
                'first_name': data['first_name'],
                'last_name': data['last_name'],
                'email': data['email'],
            }
        )
        if not created:
            # Update name/email if changed
            patient.first_name = data['first_name']
            patient.last_name = data['last_name']
            patient.email = data['email']
            patient.save(update_fields=['first_name', 'last_name', 'email'])

        return self._create_appointment(
            patient=patient,
            dentist_id=data['dentist_id'],
            appointment_type_id=data['appointment_type_id'],
            start_time=data['start_time'],
            source=Appointment.Source.ONLINE_SELF,
            notes=data.get('notes', ''),
            created_by=None,
        )

    def create_receptionist_booking(self, data: dict, created_by) -> Appointment:
        """Create booking by receptionist on behalf of patient."""
        try:
            patient = Patient.objects.get(id=data['patient_id'])
        except Patient.DoesNotExist:
            raise ValueError('Patient not found.')

        return self._create_appointment(
            patient=patient,
            dentist_id=data['dentist_id'],
            appointment_type_id=data['appointment_type_id'],
            start_time=data['start_time'],
            source=data.get('source', Appointment.Source.ONLINE_RECEPTIONIST),
            notes=data.get('notes', ''),
            created_by=created_by,
        )

    @transaction.atomic
    def _create_appointment(
        self,
        patient: Patient,
        dentist_id: int,
        appointment_type_id: int,
        start_time,
        source: str,
        notes: str = '',
        created_by=None,
    ) -> Appointment:
        """Core appointment creation with validation and race condition handling."""

        # Validate dentist
        try:
            dentist = Dentist.objects.get(id=dentist_id, is_active=True)
        except Dentist.DoesNotExist:
            raise ValueError('Dentist not found or inactive.')

        # Validate appointment type
        try:
            appt_type = AppointmentType.objects.get(
                id=appointment_type_id, is_active=True
            )
        except AppointmentType.DoesNotExist:
            raise ValueError('Appointment type not found or inactive.')

        # Calculate end time
        end_time = start_time + timedelta(minutes=appt_type.duration_minutes)

        # Check availability (application-level)
        if not self.availability.is_slot_available(dentist_id, start_time, end_time):
            raise ValueError(
                'This time slot is no longer available. '
                'Please select a different time.'
            )

        # Don't allow booking in the past
        if start_time < timezone.now():
            raise ValueError('Cannot book appointments in the past.')

        # Create appointment (DB constraint will catch race conditions)
        try:
            appointment = Appointment.objects.create(
                patient=patient,
                dentist=dentist,
                appointment_type=appt_type,
                start_time=start_time,
                end_time=end_time,
                status=Appointment.Status.CONFIRMED,
                source=source,
                notes=notes,
                created_by=created_by,
            )
        except IntegrityError:
            raise ValueError(
                'This time slot was just booked by another patient. '
                'Please select a different time.'
            )

        # Trigger confirmation notification (async via Celery)
        try:
            from notifications.tasks import send_booking_confirmation
            send_booking_confirmation.delay(appointment.id)
        except Exception:
            pass  # Don't fail booking if notification queue is down

        return appointment

    def cancel_appointment(self, appointment: Appointment, reason: str = '', cancelled_by=None):
        """Cancel an appointment and potentially notify waitlist."""
        if appointment.status in (Appointment.Status.CANCELLED, Appointment.Status.COMPLETED):
            raise ValueError(f'Cannot cancel appointment with status: {appointment.status}')

        appointment.status = Appointment.Status.CANCELLED
        appointment.cancellation_reason = reason
        appointment.save(update_fields=['status', 'cancellation_reason', 'updated_at'])

        # Trigger cancellation notification
        try:
            from notifications.tasks import send_cancellation_notice
            send_cancellation_notice.delay(appointment.id)
        except Exception:
            pass

        # Check waitlist for this slot
        try:
            from notifications.tasks import process_waitlist_for_slot
            process_waitlist_for_slot.delay(
                dentist_id=appointment.dentist_id,
                date_str=appointment.start_time.date().isoformat(),
                appointment_type_id=appointment.appointment_type_id,
            )
        except Exception:
            pass

        return appointment

    def reschedule_appointment(
        self,
        appointment: Appointment,
        new_start_time,
        new_dentist_id: int = None,
    ) -> Appointment:
        """Reschedule an existing appointment."""
        if appointment.status in (Appointment.Status.CANCELLED, Appointment.Status.COMPLETED):
            raise ValueError(f'Cannot reschedule appointment with status: {appointment.status}')

        dentist_id = new_dentist_id or appointment.dentist_id
        end_time = new_start_time + timedelta(
            minutes=appointment.appointment_type.duration_minutes
        )

        # Check new slot availability
        if not self.availability.is_slot_available(dentist_id, new_start_time, end_time):
            raise ValueError('The new time slot is not available.')

        # Update appointment
        old_start = appointment.start_time
        appointment.start_time = new_start_time
        appointment.end_time = end_time
        if new_dentist_id:
            appointment.dentist_id = new_dentist_id
        appointment.save(update_fields=[
            'start_time', 'end_time', 'dentist_id', 'updated_at'
        ])

        # Send reschedule notification
        try:
            from notifications.tasks import send_reschedule_notice
            send_reschedule_notice.delay(appointment.id)
        except Exception:
            pass

        return appointment
