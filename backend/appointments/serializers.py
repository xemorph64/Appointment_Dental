from rest_framework import serializers
from .models import Appointment, WaitlistEntry
from patients.serializers import PatientSerializer
from scheduling.serializers import DentistSerializer
from clinic_config.serializers import AppointmentTypeSerializer


class AppointmentSerializer(serializers.ModelSerializer):
    patient_detail = PatientSerializer(source='patient', read_only=True)
    dentist_detail = DentistSerializer(source='dentist', read_only=True)
    appointment_type_detail = AppointmentTypeSerializer(source='appointment_type', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    source_display = serializers.CharField(source='get_source_display', read_only=True)

    class Meta:
        model = Appointment
        fields = (
            'id', 'patient', 'dentist', 'appointment_type',
            'patient_detail', 'dentist_detail', 'appointment_type_detail',
            'start_time', 'end_time', 'status', 'status_display',
            'source', 'source_display', 'notes', 'cancellation_reason',
            'created_by', 'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'created_by', 'created_at', 'updated_at')


class AppointmentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = (
            'patient', 'dentist', 'appointment_type',
            'start_time', 'end_time', 'source', 'notes',
        )


class AppointmentUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = ('status', 'notes', 'cancellation_reason')


class GuestBookingSerializer(serializers.Serializer):
    """For guest (unauthenticated) bookings."""
    # Patient info
    first_name = serializers.CharField(max_length=100)
    last_name = serializers.CharField(max_length=100)
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=20)

    # Appointment info
    dentist_id = serializers.IntegerField()
    appointment_type_id = serializers.IntegerField()
    start_time = serializers.DateTimeField()
    notes = serializers.CharField(required=False, allow_blank=True, default='')


class ReceptionistBookingSerializer(serializers.Serializer):
    """For receptionist booking on behalf of patient."""
    patient_id = serializers.IntegerField()
    dentist_id = serializers.IntegerField()
    appointment_type_id = serializers.IntegerField()
    start_time = serializers.DateTimeField()
    source = serializers.ChoiceField(
        choices=[
            ('online_receptionist', 'Online (Receptionist)'),
            ('phone', 'Phone'),
            ('walk_in', 'Walk-in'),
        ],
        default='online_receptionist',
    )
    notes = serializers.CharField(required=False, allow_blank=True, default='')


class WaitlistEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = WaitlistEntry
        fields = (
            'id', 'patient', 'appointment_type', 'preferred_dentist',
            'date_range_start', 'date_range_end', 'time_preference',
            'status', 'notified_at', 'expires_at', 'created_at',
        )
        read_only_fields = ('id', 'status', 'notified_at', 'expires_at', 'created_at')
