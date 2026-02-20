from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import action
from django.utils import timezone
from django.db.models import Q
from datetime import datetime, timedelta
from .models import Appointment, WaitlistEntry
from .serializers import (
    AppointmentSerializer, AppointmentCreateSerializer,
    AppointmentUpdateSerializer, GuestBookingSerializer,
    WaitlistEntrySerializer, ReceptionistBookingSerializer,
)
from .services import BookingService
from accounts.permissions import IsStaff, IsAdminOrReceptionist, IsOwnerOrStaff


class AppointmentListView(generics.ListAPIView):
    """List appointments with filters."""
    serializer_class = AppointmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = Appointment.objects.select_related(
            'patient', 'dentist__user', 'appointment_type'
        )

        if user.role in ('admin', 'receptionist'):
            pass  # See all
        elif user.role == 'dentist':
            qs = qs.filter(dentist__user=user)
        else:
            qs = qs.filter(patient__user=user)

        # Date filters
        date_str = self.request.query_params.get('date')
        if date_str:
            try:
                target = datetime.strptime(date_str, '%Y-%m-%d').date()
                qs = qs.filter(start_time__date=target)
            except ValueError:
                pass

        start = self.request.query_params.get('start')
        end = self.request.query_params.get('end')
        if start:
            qs = qs.filter(start_time__date__gte=start)
        if end:
            qs = qs.filter(start_time__date__lte=end)

        # Status filter
        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter)

        # Dentist filter
        dentist_id = self.request.query_params.get('dentist_id')
        if dentist_id:
            qs = qs.filter(dentist_id=dentist_id)

        return qs


class AppointmentDetailView(generics.RetrieveUpdateAPIView):
    """View or update an appointment."""
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrStaff]
    queryset = Appointment.objects.select_related(
        'patient', 'dentist__user', 'appointment_type'
    )

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return AppointmentUpdateSerializer
        return AppointmentSerializer


class GuestBookingView(APIView):
    """Public: book appointment without login (guest flow)."""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = GuestBookingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        service = BookingService()
        try:
            appointment = service.create_guest_booking(
                data=serializer.validated_data
            )
            return Response(
                AppointmentSerializer(appointment).data,
                status=status.HTTP_201_CREATED,
            )
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )


class ReceptionistBookingView(APIView):
    """Staff: book appointment on behalf of patient."""
    permission_classes = [IsAdminOrReceptionist]

    def post(self, request):
        serializer = ReceptionistBookingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        service = BookingService()
        try:
            appointment = service.create_receptionist_booking(
                data=serializer.validated_data,
                created_by=request.user,
            )
            return Response(
                AppointmentSerializer(appointment).data,
                status=status.HTTP_201_CREATED,
            )
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )


class AppointmentCancelView(APIView):
    """Cancel an appointment."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        try:
            appointment = Appointment.objects.get(pk=pk)
        except Appointment.DoesNotExist:
            return Response(
                {'error': 'Appointment not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Check permissions
        user = request.user
        if user.role == 'patient':
            if not appointment.patient.user or appointment.patient.user != user:
                return Response(
                    {'error': 'Not authorized.'},
                    status=status.HTTP_403_FORBIDDEN,
                )

        reason = request.data.get('reason', '')
        service = BookingService()
        try:
            service.cancel_appointment(appointment, reason=reason, cancelled_by=user)
            return Response({'detail': 'Appointment cancelled successfully.'})
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class AppointmentCheckInView(APIView):
    """Receptionist: mark patient as checked in."""
    permission_classes = [IsAdminOrReceptionist]

    def post(self, request, pk):
        try:
            appointment = Appointment.objects.get(pk=pk)
        except Appointment.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        if appointment.status != Appointment.Status.CONFIRMED:
            return Response(
                {'error': f'Cannot check in appointment with status: {appointment.status}'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        appointment.status = Appointment.Status.CHECKED_IN
        appointment.save(update_fields=['status', 'updated_at'])
        return Response(AppointmentSerializer(appointment).data)


class AppointmentCompleteView(APIView):
    """Staff: mark appointment as completed."""
    permission_classes = [IsStaff]

    def post(self, request, pk):
        try:
            appointment = Appointment.objects.get(pk=pk)
        except Appointment.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        if appointment.status not in (Appointment.Status.CHECKED_IN, Appointment.Status.CONFIRMED):
            return Response(
                {'error': f'Cannot complete appointment with status: {appointment.status}'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        appointment.status = Appointment.Status.COMPLETED
        appointment.notes = request.data.get('notes', appointment.notes)
        appointment.save(update_fields=['status', 'notes', 'updated_at'])
        return Response(AppointmentSerializer(appointment).data)


class AppointmentNoShowView(APIView):
    """Receptionist: mark as no-show."""
    permission_classes = [IsAdminOrReceptionist]

    def post(self, request, pk):
        try:
            appointment = Appointment.objects.get(pk=pk)
        except Appointment.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        if appointment.status in (Appointment.Status.CANCELLED, Appointment.Status.COMPLETED):
            return Response(
                {'error': f'Cannot mark no-show for status: {appointment.status}'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        appointment.status = Appointment.Status.NO_SHOW
        appointment.save(update_fields=['status', 'updated_at'])

        # Increment patient no-show count
        patient = appointment.patient
        patient.no_show_count += 1
        patient.save(update_fields=['no_show_count'])

        return Response(AppointmentSerializer(appointment).data)


class TodayAppointmentsView(generics.ListAPIView):
    """Dashboard: today's appointments grouped by dentist."""
    serializer_class = AppointmentSerializer
    permission_classes = [IsStaff]
    pagination_class = None

    def get_queryset(self):
        today = timezone.now().date()
        qs = Appointment.objects.filter(
            start_time__date=today
        ).exclude(
            status=Appointment.Status.CANCELLED
        ).select_related(
            'patient', 'dentist__user', 'appointment_type'
        ).order_by('dentist', 'start_time')

        user = self.request.user
        if user.role == 'dentist':
            qs = qs.filter(dentist__user=user)

        return qs


class WaitlistEntryListCreateView(generics.ListCreateAPIView):
    """Manage waitlist entries."""
    serializer_class = WaitlistEntrySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ('admin', 'receptionist'):
            return WaitlistEntry.objects.filter(
                status=WaitlistEntry.Status.WAITING
            )
        return WaitlistEntry.objects.filter(patient__user=user)


class WaitlistEntryCancelView(APIView):
    """Cancel a waitlist entry."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        try:
            entry = WaitlistEntry.objects.get(pk=pk)
        except WaitlistEntry.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        entry.status = WaitlistEntry.Status.CANCELLED
        entry.save(update_fields=['status'])
        return Response({'detail': 'Waitlist entry cancelled.'})
