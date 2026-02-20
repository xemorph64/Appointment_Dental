from rest_framework import serializers
from .models import ClinicSettings, AppointmentType, Holiday


class ClinicSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClinicSettings
        fields = (
            'clinic_name', 'address', 'phone', 'email', 'timezone',
            'slot_granularity_minutes', 'max_advance_booking_days',
            'cancellation_window_hours', 'no_show_threshold',
        )


class AppointmentTypeSerializer(serializers.ModelSerializer):
    total_duration = serializers.ReadOnlyField()

    class Meta:
        model = AppointmentType
        fields = (
            'id', 'name', 'description', 'duration_minutes',
            'buffer_minutes', 'total_duration', 'color',
            'requires_specialist', 'is_active', 'sort_order',
        )
        read_only_fields = ('id',)


class HolidaySerializer(serializers.ModelSerializer):
    class Meta:
        model = Holiday
        fields = ('id', 'date', 'name', 'is_full_day', 'dentist')
        read_only_fields = ('id',)
