from rest_framework import serializers
from .models import Dentist, DentistSchedule, ScheduleOverride


class DentistSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    first_name = serializers.CharField(source='user.first_name', read_only=True)
    last_name = serializers.CharField(source='user.last_name', read_only=True)

    class Meta:
        model = Dentist
        fields = (
            'id', 'name', 'first_name', 'last_name',
            'specializations', 'license_number', 'is_active',
        )
        read_only_fields = ('id',)

    def get_name(self, obj):
        return str(obj)


class DentistScheduleSerializer(serializers.ModelSerializer):
    day_name = serializers.CharField(source='get_day_of_week_display', read_only=True)

    class Meta:
        model = DentistSchedule
        fields = (
            'id', 'dentist', 'day_of_week', 'day_name',
            'start_time', 'end_time', 'is_active',
        )
        read_only_fields = ('id', 'dentist')

    def validate(self, attrs):
        start = attrs.get('start_time')
        end = attrs.get('end_time')
        if start and end and start >= end:
            raise serializers.ValidationError('Start time must be before end time.')
        return attrs


class ScheduleOverrideSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScheduleOverride
        fields = (
            'id', 'dentist', 'date', 'is_available',
            'start_time', 'end_time', 'reason',
        )
        read_only_fields = ('id', 'dentist')

    def validate(self, attrs):
        if attrs.get('is_available') and not (attrs.get('start_time') and attrs.get('end_time')):
            raise serializers.ValidationError(
                'Start and end times are required when marking as available.'
            )
        return attrs
