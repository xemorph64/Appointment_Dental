from rest_framework import generics, permissions
from .models import ClinicSettings, AppointmentType, Holiday
from .serializers import (
    ClinicSettingsSerializer, AppointmentTypeSerializer, HolidaySerializer,
)
from accounts.permissions import IsAdmin, IsAdminOrReceptionist


class ClinicSettingsView(generics.RetrieveUpdateAPIView):
    """Get or update clinic settings."""
    serializer_class = ClinicSettingsSerializer
    permission_classes = [IsAdmin]

    def get_object(self):
        return ClinicSettings.get_settings()


class PublicClinicInfoView(generics.RetrieveAPIView):
    """Public: get basic clinic info."""
    serializer_class = ClinicSettingsSerializer
    permission_classes = [permissions.AllowAny]

    def get_object(self):
        return ClinicSettings.get_settings()


class AppointmentTypeListCreateView(generics.ListCreateAPIView):
    """List (public) or create (admin) appointment types."""
    serializer_class = AppointmentTypeSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [IsAdmin()]

    def get_queryset(self):
        qs = AppointmentType.objects.all()
        if self.request.method == 'GET' and not (
            self.request.user.is_authenticated and self.request.user.role == 'admin'
        ):
            qs = qs.filter(is_active=True)
        return qs


class AppointmentTypeDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin: manage appointment type."""
    serializer_class = AppointmentTypeSerializer
    permission_classes = [IsAdmin]
    queryset = AppointmentType.objects.all()


class HolidayListCreateView(generics.ListCreateAPIView):
    """Admin/Receptionist: manage holidays."""
    serializer_class = HolidaySerializer
    permission_classes = [IsAdminOrReceptionist]
    queryset = Holiday.objects.all()


class HolidayDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin/Receptionist: manage a holiday."""
    serializer_class = HolidaySerializer
    permission_classes = [IsAdminOrReceptionist]
    queryset = Holiday.objects.all()
