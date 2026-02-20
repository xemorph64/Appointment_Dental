from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Dentist, DentistSchedule, ScheduleOverride
from .serializers import (
    DentistSerializer, DentistScheduleSerializer,
    ScheduleOverrideSerializer,
)
from .services import AvailabilityService
from accounts.permissions import IsAdmin, IsAdminOrReceptionist, IsStaff
from datetime import datetime, date


class DentistListView(generics.ListAPIView):
    """Public: list active dentists."""
    serializer_class = DentistSerializer
    permission_classes = [permissions.AllowAny]
    queryset = Dentist.objects.filter(is_active=True)
    pagination_class = None


class DentistDetailView(generics.RetrieveUpdateAPIView):
    """Admin: manage dentist details."""
    serializer_class = DentistSerializer
    permission_classes = [IsAdmin]
    queryset = Dentist.objects.all()


class DentistScheduleListCreateView(generics.ListCreateAPIView):
    """Admin: manage dentist recurring schedules."""
    serializer_class = DentistScheduleSerializer
    permission_classes = [IsAdminOrReceptionist]

    def get_queryset(self):
        dentist_id = self.kwargs.get('dentist_id')
        return DentistSchedule.objects.filter(dentist_id=dentist_id)

    def perform_create(self, serializer):
        serializer.save(dentist_id=self.kwargs['dentist_id'])


class DentistScheduleDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin: edit/delete a schedule entry."""
    serializer_class = DentistScheduleSerializer
    permission_classes = [IsAdminOrReceptionist]
    queryset = DentistSchedule.objects.all()


class ScheduleOverrideListCreateView(generics.ListCreateAPIView):
    """Admin/Receptionist: manage schedule overrides."""
    serializer_class = ScheduleOverrideSerializer
    permission_classes = [IsAdminOrReceptionist]

    def get_queryset(self):
        dentist_id = self.kwargs.get('dentist_id')
        return ScheduleOverride.objects.filter(dentist_id=dentist_id)

    def perform_create(self, serializer):
        serializer.save(dentist_id=self.kwargs['dentist_id'])


class ScheduleOverrideDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin/Receptionist: edit/delete an override."""
    serializer_class = ScheduleOverrideSerializer
    permission_classes = [IsAdminOrReceptionist]
    queryset = ScheduleOverride.objects.all()


class AvailabilityView(APIView):
    """Public: get available time slots for booking."""
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        date_str = request.query_params.get('date')
        dentist_id = request.query_params.get('dentist_id')
        appointment_type_id = request.query_params.get('type_id')

        if not date_str or not appointment_type_id:
            return Response(
                {'error': 'date and type_id are required parameters.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'Invalid date format. Use YYYY-MM-DD.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        service = AvailabilityService()
        slots = service.get_available_slots(
            target_date=target_date,
            appointment_type_id=int(appointment_type_id),
            dentist_id=int(dentist_id) if dentist_id else None,
        )
        return Response(slots)


class AvailableDatesView(APIView):
    """Public: get dates with availability in a date range."""
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        start_str = request.query_params.get('start')
        end_str = request.query_params.get('end')
        appointment_type_id = request.query_params.get('type_id')
        dentist_id = request.query_params.get('dentist_id')

        if not start_str or not end_str or not appointment_type_id:
            return Response(
                {'error': 'start, end, and type_id are required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            start_date = datetime.strptime(start_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_str, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'Invalid date format. Use YYYY-MM-DD.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        service = AvailabilityService()
        dates = service.get_available_dates(
            start_date=start_date,
            end_date=end_date,
            appointment_type_id=int(appointment_type_id),
            dentist_id=int(dentist_id) if dentist_id else None,
        )
        return Response({'available_dates': dates})
