"""
Notification tasks — Celery async tasks for SMS/Email notifications.

Uses console output for development. Replace with Twilio/SendGrid for production.
"""

import logging
from celery import shared_task
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from datetime import timedelta

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def send_booking_confirmation(self, appointment_id):
    """Send booking confirmation via email (and SMS in production)."""
    from appointments.models import Appointment
    from .models import NotificationLog

    try:
        appointment = Appointment.objects.select_related(
            'patient', 'dentist__user', 'appointment_type'
        ).get(id=appointment_id)
    except Appointment.DoesNotExist:
        logger.error(f"Appointment {appointment_id} not found for confirmation.")
        return

    patient = appointment.patient
    subject = f"Appointment Confirmed - {appointment.start_time.strftime('%B %d, %Y at %I:%M %p')}"
    message = (
        f"Dear {patient.first_name},\n\n"
        f"Your dental appointment has been confirmed!\n\n"
        f"Details:\n"
        f"  Date: {appointment.start_time.strftime('%A, %B %d, %Y')}\n"
        f"  Time: {appointment.start_time.strftime('%I:%M %p')}\n"
        f"  Dentist: {appointment.dentist}\n"
        f"  Type: {appointment.appointment_type.name}\n"
        f"  Duration: {appointment.appointment_type.duration_minutes} minutes\n\n"
        f"To cancel or reschedule, visit: {settings.FRONTEND_URL}/appointments\n\n"
        f"Thank you!"
    )

    # Log the notification
    log = NotificationLog.objects.create(
        appointment=appointment,
        patient=patient,
        channel=NotificationLog.Channel.EMAIL,
        notification_type=NotificationLog.NotificationType.CONFIRMATION,
        message=message,
    )

    try:
        if patient.email:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[patient.email],
                fail_silently=False,
            )
            log.status = NotificationLog.DeliveryStatus.SENT
            log.sent_at = timezone.now()
            log.save(update_fields=['status', 'sent_at'])
            logger.info(f"Confirmation email sent for appointment {appointment_id}")
        else:
            log.status = NotificationLog.DeliveryStatus.FAILED
            log.error_details = "No email address on file"
            log.save(update_fields=['status', 'error_details'])
    except Exception as exc:
        log.status = NotificationLog.DeliveryStatus.FAILED
        log.error_details = str(exc)
        log.save(update_fields=['status', 'error_details'])
        logger.error(f"Failed to send confirmation for appointment {appointment_id}: {exc}")
        raise self.retry(exc=exc)


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def send_cancellation_notice(self, appointment_id):
    """Send cancellation notification."""
    from appointments.models import Appointment
    from .models import NotificationLog

    try:
        appointment = Appointment.objects.select_related(
            'patient', 'dentist__user', 'appointment_type'
        ).get(id=appointment_id)
    except Appointment.DoesNotExist:
        return

    patient = appointment.patient
    message = (
        f"Dear {patient.first_name},\n\n"
        f"Your appointment on {appointment.start_time.strftime('%A, %B %d, %Y at %I:%M %p')} "
        f"with {appointment.dentist} has been cancelled.\n\n"
        f"To book a new appointment, visit: {settings.FRONTEND_URL}/book\n\n"
        f"Thank you!"
    )

    log = NotificationLog.objects.create(
        appointment=appointment,
        patient=patient,
        channel=NotificationLog.Channel.EMAIL,
        notification_type=NotificationLog.NotificationType.CANCELLATION,
        message=message,
    )

    try:
        if patient.email:
            send_mail(
                subject='Appointment Cancelled',
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[patient.email],
                fail_silently=False,
            )
            log.status = NotificationLog.DeliveryStatus.SENT
            log.sent_at = timezone.now()
            log.save(update_fields=['status', 'sent_at'])
    except Exception as exc:
        log.status = NotificationLog.DeliveryStatus.FAILED
        log.error_details = str(exc)
        log.save(update_fields=['status', 'error_details'])
        raise self.retry(exc=exc)


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def send_reschedule_notice(self, appointment_id):
    """Send reschedule notification."""
    from appointments.models import Appointment
    from .models import NotificationLog

    try:
        appointment = Appointment.objects.select_related(
            'patient', 'dentist__user', 'appointment_type'
        ).get(id=appointment_id)
    except Appointment.DoesNotExist:
        return

    patient = appointment.patient
    message = (
        f"Dear {patient.first_name},\n\n"
        f"Your appointment has been rescheduled.\n\n"
        f"New Details:\n"
        f"  Date: {appointment.start_time.strftime('%A, %B %d, %Y')}\n"
        f"  Time: {appointment.start_time.strftime('%I:%M %p')}\n"
        f"  Dentist: {appointment.dentist}\n\n"
        f"Thank you!"
    )

    log = NotificationLog.objects.create(
        appointment=appointment,
        patient=patient,
        channel=NotificationLog.Channel.EMAIL,
        notification_type=NotificationLog.NotificationType.RESCHEDULE,
        message=message,
    )

    try:
        if patient.email:
            send_mail(
                subject='Appointment Rescheduled',
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[patient.email],
                fail_silently=False,
            )
            log.status = NotificationLog.DeliveryStatus.SENT
            log.sent_at = timezone.now()
            log.save(update_fields=['status', 'sent_at'])
    except Exception as exc:
        log.status = NotificationLog.DeliveryStatus.FAILED
        log.error_details = str(exc)
        log.save(update_fields=['status', 'error_details'])
        raise self.retry(exc=exc)


@shared_task
def send_appointment_reminders():
    """
    Periodic task: send reminders for appointments happening in ~48 hours.
    Should be run hourly by Celery Beat.
    """
    from appointments.models import Appointment
    from .models import NotificationLog

    now = timezone.now()
    window_start = now + timedelta(hours=47)
    window_end = now + timedelta(hours=49)

    appointments = Appointment.objects.filter(
        start_time__gte=window_start,
        start_time__lte=window_end,
        status=Appointment.Status.CONFIRMED,
    ).select_related('patient', 'dentist__user', 'appointment_type')

    for appointment in appointments:
        # Check if reminder already sent
        already_sent = NotificationLog.objects.filter(
            appointment=appointment,
            notification_type=NotificationLog.NotificationType.REMINDER_48H,
        ).exists()

        if not already_sent:
            _send_reminder(appointment, '48h')


@shared_task
def send_same_day_reminders():
    """
    Periodic task: send 2-hour reminders.
    Should be run every 15 minutes by Celery Beat.
    """
    from appointments.models import Appointment
    from .models import NotificationLog

    now = timezone.now()
    window_start = now + timedelta(hours=1, minutes=45)
    window_end = now + timedelta(hours=2, minutes=15)

    appointments = Appointment.objects.filter(
        start_time__gte=window_start,
        start_time__lte=window_end,
        status=Appointment.Status.CONFIRMED,
    ).select_related('patient', 'dentist__user')

    for appointment in appointments:
        already_sent = NotificationLog.objects.filter(
            appointment=appointment,
            notification_type=NotificationLog.NotificationType.REMINDER_2H,
        ).exists()

        if not already_sent:
            _send_reminder(appointment, '2h')


def _send_reminder(appointment, reminder_type):
    """Helper to send a reminder notification."""
    from .models import NotificationLog

    patient = appointment.patient
    if reminder_type == '48h':
        subject = f"Reminder: Dental Appointment in 2 Days"
        notif_type = NotificationLog.NotificationType.REMINDER_48H
    else:
        subject = f"Reminder: Dental Appointment Today at {appointment.start_time.strftime('%I:%M %p')}"
        notif_type = NotificationLog.NotificationType.REMINDER_2H

    message = (
        f"Dear {patient.first_name},\n\n"
        f"This is a reminder about your upcoming dental appointment:\n\n"
        f"  Date: {appointment.start_time.strftime('%A, %B %d, %Y')}\n"
        f"  Time: {appointment.start_time.strftime('%I:%M %p')}\n"
        f"  Dentist: {appointment.dentist}\n\n"
        f"To cancel, visit: {settings.FRONTEND_URL}/appointments\n\n"
        f"See you soon!"
    )

    log = NotificationLog.objects.create(
        appointment=appointment,
        patient=patient,
        channel=NotificationLog.Channel.EMAIL,
        notification_type=notif_type,
        message=message,
    )

    try:
        if patient.email:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[patient.email],
                fail_silently=False,
            )
            log.status = NotificationLog.DeliveryStatus.SENT
            log.sent_at = timezone.now()
            log.save(update_fields=['status', 'sent_at'])
    except Exception:
        log.status = NotificationLog.DeliveryStatus.FAILED
        log.save(update_fields=['status'])


@shared_task
def process_waitlist_for_slot(dentist_id, date_str, appointment_type_id):
    """
    When a slot opens up (cancellation), check waitlist and notify.
    """
    from appointments.models import WaitlistEntry
    from datetime import datetime

    target_date = datetime.strptime(date_str, '%Y-%m-%d').date()

    entries = WaitlistEntry.objects.filter(
        status=WaitlistEntry.Status.WAITING,
        appointment_type_id=appointment_type_id,
        date_range_start__lte=target_date,
        date_range_end__gte=target_date,
    ).order_by('created_at')

    # Filter by preferred dentist if set
    for entry in entries:
        if entry.preferred_dentist_id and entry.preferred_dentist_id != dentist_id:
            continue

        # Mark as offered and notify
        entry.status = WaitlistEntry.Status.OFFERED
        entry.notified_at = timezone.now()
        entry.expires_at = timezone.now() + timedelta(hours=2)
        entry.save(update_fields=['status', 'notified_at', 'expires_at'])

        # Send notification
        patient = entry.patient
        if patient.email:
            send_mail(
                subject='A slot has opened up!',
                message=(
                    f"Dear {patient.first_name},\n\n"
                    f"A slot has become available for {entry.appointment_type.name} "
                    f"on {target_date.strftime('%A, %B %d, %Y')}.\n\n"
                    f"Book now at: {settings.FRONTEND_URL}/book\n\n"
                    f"This offer expires in 2 hours.\n\n"
                    f"Thank you!"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[patient.email],
                fail_silently=True,
            )

        break  # Only notify one person at a time
