from rest_framework import serializers
from .models import Patient


class PatientSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()

    class Meta:
        model = Patient
        fields = (
            'id', 'user', 'first_name', 'last_name', 'full_name',
            'email', 'phone', 'date_of_birth', 'address',
            'emergency_contact_name', 'emergency_contact_phone',
            'medical_notes', 'no_show_count', 'primary_account',
            'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'user', 'no_show_count', 'created_at', 'updated_at')


class PatientCreateSerializer(serializers.ModelSerializer):
    """Quick-add patient (receptionist flow)."""

    class Meta:
        model = Patient
        fields = (
            'first_name', 'last_name', 'email', 'phone',
            'date_of_birth', 'address', 'medical_notes',
            'emergency_contact_name', 'emergency_contact_phone',
        )
