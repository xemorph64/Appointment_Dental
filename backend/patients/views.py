from rest_framework import generics, permissions, status
from rest_framework.response import Response
from .models import Patient
from .serializers import PatientSerializer, PatientCreateSerializer
from accounts.permissions import IsAdminOrReceptionist, IsStaff


class PatientListCreateView(generics.ListCreateAPIView):
    """List patients (staff) or create new patient."""
    permission_classes = [IsStaff]
    search_fields = ['first_name', 'last_name', 'phone', 'email']
    filterset_fields = ['no_show_count']

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PatientCreateSerializer
        return PatientSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in ('admin', 'receptionist'):
            return Patient.objects.all()
        if user.role == 'dentist':
            return Patient.objects.filter(
                appointments__dentist__user=user
            ).distinct()
        return Patient.objects.filter(user=user)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class PatientDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Get, update, or delete a patient record."""
    serializer_class = PatientSerializer
    permission_classes = [IsStaff]
    queryset = Patient.objects.all()


class PatientSearchView(generics.ListAPIView):
    """Quick search patients by name, phone, or DOB."""
    serializer_class = PatientSerializer
    permission_classes = [IsStaff]
    pagination_class = None

    def get_queryset(self):
        qs = Patient.objects.all()
        q = self.request.query_params.get('q', '').strip()
        if q:
            from django.db.models import Q
            qs = qs.filter(
                Q(first_name__icontains=q) |
                Q(last_name__icontains=q) |
                Q(phone__icontains=q) |
                Q(email__icontains=q)
            )
        return qs[:20]


class MyProfileView(generics.RetrieveUpdateAPIView):
    """Patient: view/edit own profile."""
    serializer_class = PatientSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        patient, _ = Patient.objects.get_or_create(
            user=self.request.user,
            defaults={
                'first_name': self.request.user.first_name,
                'last_name': self.request.user.last_name,
                'email': self.request.user.email,
                'phone': self.request.user.phone,
            }
        )
        return patient
